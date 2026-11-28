# accounts.py
# Everything about accounts that is NOT a screen: passwords, sessions (staying signed in) and password reset links.
#
# Two different parts of the app use this file:
#   - the Streamlit screens (auth.py, views/account.py), which run inside a Streamlit page;
#   - the small web routes in server.py, which run OUTSIDE any Streamlit page (they answer the browser directly).
# That's why this file never uses st.*: it must work in both places.
#
# Our "database" is a few JSON files in data/ (private, never in git):
#   users.json              accounts: name, student ID, password hash
#   sessions.json           who is signed in where: only the HASH of each session code, with an expiry date
#   password_resets.json    reset links: only the HASH of each link code, with a 1-hour expiry date
#   session_handoffs.json   one-time codes that let the browser pick up its cookie right after login (2 minutes)
#
# Rule used everywhere: we never store a secret code itself, only its SHA-256 hash. If someone copied these files,
# they still couldn't sign in as anyone. (The only exception: a handoff keeps the session code for at most 2 minutes,
# until the browser collects it.)

import hashlib
import hmac
import json
import os
import re
import secrets
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path

DATA = Path(__file__).parent / "data"
USERS_FILE = DATA / "users.json"
SESSIONS_FILE = DATA / "sessions.json"
RESETS_FILE = DATA / "password_resets.json"
HANDOFFS_FILE = DATA / "session_handoffs.json"

SESSION_DAYS = 30                       # a session ends after 30 days WITHOUT a visit (each visit restarts the 30 days)
SLIDE_EVERY = timedelta(minutes=5)      # don't rewrite sessions.json on every click: at most every 5 minutes
RESET_MINUTES = 60                      # a reset link works for 1 hour
HANDOFF_SECONDS = 120                   # the browser has 2 minutes to collect its cookie after login
COOKIE_NAME = "baousala_session"        # name of the cookie in the browser

# The password rules. ONE list, used by the server (password_problems below) AND by the strength bar in the browser
# (ui.password_meter turns these patterns into JavaScript). Change a rule here and both sides change together.
PASSWORD_RULES = [
    ("At least 8 characters", r".{8,}"),
    ("An uppercase letter (A-Z)", r"[A-Z]"),
    ("A lowercase letter (a-z)", r"[a-z]"),
    ("A number (0-9)", r"[0-9]"),
    ("A symbol (for example ! ? @ # -)", r"[^A-Za-z0-9]"),
]

# The Streamlit page and the web routes can run at the same moment (two threads). The lock makes them take turns,
# so one can't overwrite what the other just saved.
_lock = threading.RLock()


def _now():
    return datetime.now(timezone.utc)


def _iso(moment):
    return moment.isoformat(timespec="seconds")


# ---------------------------------------------------------------
# 1. Reading and saving the JSON files
# ---------------------------------------------------------------
def load(path):
    with _lock:
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError):
            return {}


def save(path, data):
    """Write to a temporary file first, then swap it in: if the app crashes mid-write, the old file is still whole."""
    with _lock:
        temporary = path.with_suffix(".tmp")
        temporary.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
        os.replace(temporary, path)


def _hash(code):
    """SHA-256 of a random code (fast is fine here: the codes are long and random, unlike passwords)."""
    return hashlib.sha256((code or "").encode()).hexdigest()


def _still_valid(entry):
    return datetime.fromisoformat(entry["expires"]) > _now()


def _without_expired(entries):
    return {key: entry for key, entry in entries.items() if _still_valid(entry)}


# ---------------------------------------------------------------
# 2. Passwords
# ---------------------------------------------------------------
def hash_password(password, salt=None):
    """PBKDF2: scramble the password 200,000 times with a random salt, so guessing is very slow."""
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 200_000).hex()
    return salt, digest


def password_ok(password, salt, digest):
    return hmac.compare_digest(hash_password(password, salt)[1], digest)


def password_problems(password):
    """The rules this password does NOT follow yet (an empty list means it's strong enough)."""
    return [label for label, pattern in PASSWORD_RULES if not re.search(pattern, password or "")]


def _new_password_error(password, password2):
    """Shared checks for sign up, password change and password reset. Returns an error message or None."""
    problems = password_problems(password)
    if problems:
        return "Your password still needs: " + "; ".join(problem.lower() for problem in problems) + "."
    if password != password2:
        return "The two passwords are not the same."
    return None


def _set_password(users, email, password):
    salt, digest = hash_password(password)
    users[email].update(salt=salt, hash=digest, password_changed=_iso(_now()))


# ---------------------------------------------------------------
# 3. Accounts
# ---------------------------------------------------------------
def find_user(login):
    """Find an account by email or student ID. Returns (email, account) or (None, None)."""
    login = (login or "").strip().lower()
    for email, account in load(USERS_FILE).items():
        if login in (email, account["student_id"]):
            return email, account
    return None, None


def check_login(login, password):
    """Email of the account if the login (email or student ID) and password match, else None."""
    email, account = find_user(login)
    if not account:
        hash_password(password or "")   # same slow work either way: the answer time doesn't reveal if the account exists
        return None
    return email if password_ok(password or "", account["salt"], account["hash"]) else None


def account_info(email):
    """Name and student ID for the footer, or None if the account no longer exists."""
    account = load(USERS_FILE).get(email)
    if not account:
        return None
    return {"email": email, "name": account["name"], "student_id": account["student_id"]}


def create_account(name, student_id, email, password, password2, agreed):
    """Create an account. Returns an error message, or None if it worked."""
    name, student_id, email = name.strip(), student_id.strip(), email.strip().lower()
    if not name or not student_id or not email or not password:
        return "Fill in every field."
    if not re.fullmatch(r"\d{4,8}", student_id):
        return "Your student ID should only contain numbers (for example 123456)."
    if not re.fullmatch(r"[a-z0-9._%+-]+@aui\.ma", email):
        return "Use your AUI Outlook email (it ends with @aui.ma)."
    error = _new_password_error(password, password2)
    if error:
        return error
    if not agreed:
        return "You need to accept the terms to create an account."
    with _lock:
        users = load(USERS_FILE)
        if email in users:
            return "An account with this email already exists. Log in instead."
        if any(a["student_id"] == student_id for a in users.values()):
            return "An account with this student ID already exists. Log in instead."
        users[email] = {"name": name, "student_id": student_id, "agreed_terms": _iso(_now())}
        _set_password(users, email, password)
        save(USERS_FILE, users)
    return None


def change_password(email, current, new, new2, keep_session=None):
    """For a signed-in student. Returns an error message, or None if it worked.
    Every OTHER session of this student ends (other browsers, other devices); keep_session stays signed in."""
    with _lock:
        users = load(USERS_FILE)
        account = users.get(email)
        if not account or not password_ok(current or "", account["salt"], account["hash"]):
            return "Your current password is not right."
        error = _new_password_error(new, new2)
        if error:
            return error
        if password_ok(new, account["salt"], account["hash"]):
            return "Choose a new password that is different from your current one."
        _set_password(users, email, new)
        save(USERS_FILE, users)
        end_all_sessions(email, keep=keep_session)
    return None


def delete_account(email):
    with _lock:
        users = load(USERS_FILE)
        users.pop(email, None)
        save(USERS_FILE, users)
        end_all_sessions(email)
        resets = load(RESETS_FILE)
        save(RESETS_FILE, {k: v for k, v in resets.items() if v["email"] != email})


# ---------------------------------------------------------------
# 4. Sessions: staying signed in
# ---------------------------------------------------------------
# After login, the browser keeps a long random code in an httpOnly cookie (JavaScript can't read it, so a bad
# script on the page can't steal it). The server keeps only the code's hash + an expiry date in sessions.json.
# Each visit pushes the expiry date 30 days further ("sliding expiration").
# Logging out deletes the hash here: from that moment the code is worthless, even if a browser still has it.

def create_session(email):
    """Start a new session. Returns the secret code (it goes into the browser's cookie, never into a file)."""
    code = secrets.token_urlsafe(32)
    with _lock:
        sessions = _without_expired(load(SESSIONS_FILE))
        sessions[_hash(code)] = {"email": email, "created": _iso(_now()),
                                 "expires": _iso(_now() + timedelta(days=SESSION_DAYS))}
        save(SESSIONS_FILE, sessions)
    return code


def check_session(code):
    """Is this session code still valid? Returns the email, or None.
    If it is valid, this visit counts: the 30 days start again."""
    if not code:
        return None
    with _lock:
        sessions = load(SESSIONS_FILE)
        key = _hash(code)
        session = sessions.get(key)
        if not session:
            return None
        if not _still_valid(session) or session["email"] not in load(USERS_FILE):
            sessions.pop(key)
            save(SESSIONS_FILE, sessions)
            return None
        new_expiry = _now() + timedelta(days=SESSION_DAYS)
        if new_expiry - datetime.fromisoformat(session["expires"]) > SLIDE_EVERY:
            session["expires"] = _iso(new_expiry)
            save(SESSIONS_FILE, sessions)
        return session["email"]


def end_session(code):
    """Log out: the session stops working immediately."""
    with _lock:
        sessions = load(SESSIONS_FILE)
        if sessions.pop(_hash(code), None):
            save(SESSIONS_FILE, sessions)


def end_all_sessions(email, keep=None):
    """End every session of this student (except `keep`, a session code to leave signed in)."""
    with _lock:
        keep_key = _hash(keep) if keep else None
        sessions = load(SESSIONS_FILE)
        save(SESSIONS_FILE, {k: v for k, v in sessions.items() if v["email"] != email or k == keep_key})


# Handoff: the login form runs inside Streamlit, which can't put a cookie in the browser by itself.
# So after login we make a one-time code; the browser sends it to server.py (/api/session/start),
# which answers with the real session cookie. The session code itself never passes through JavaScript.

def new_handoff(session_code):
    handoff = secrets.token_urlsafe(24)
    with _lock:
        handoffs = _without_expired(load(HANDOFFS_FILE))
        handoffs[_hash(handoff)] = {"session": session_code,
                                    "expires": _iso(_now() + timedelta(seconds=HANDOFF_SECONDS))}
        save(HANDOFFS_FILE, handoffs)
    return handoff


def use_handoff(handoff):
    """Exchange a one-time handoff code for the session code (works once). Returns None if unknown or too old."""
    with _lock:
        handoffs = _without_expired(load(HANDOFFS_FILE))
        entry = handoffs.pop(_hash(handoff), None)
        save(HANDOFFS_FILE, handoffs)
    return entry["session"] if entry else None


# ---------------------------------------------------------------
# 5. Forgot password: one-time reset links
# ---------------------------------------------------------------
def request_reset(email):
    """Make a reset code for this email, or return None if there is no such account.
    (The screen shows the same message either way, so nobody can test which emails have an account.)
    Asking for a new link cancels the older ones of the same student."""
    email = (email or "").strip().lower()
    with _lock:
        if email not in load(USERS_FILE):
            return None
        code = secrets.token_urlsafe(32)
        resets = {k: v for k, v in _without_expired(load(RESETS_FILE)).items() if v["email"] != email}
        resets[_hash(code)] = {"email": email, "expires": _iso(_now() + timedelta(minutes=RESET_MINUTES))}
        save(RESETS_FILE, resets)
    return code


def reset_email(code):
    """Which account does this reset link belong to? None if the link is unknown, used or expired."""
    entry = load(RESETS_FILE).get(_hash(code))
    return entry["email"] if entry and _still_valid(entry) else None


def use_reset(code, new, new2):
    """Set a new password with a reset link. Returns an error message, or None if it worked.
    The link then stops working, and every session of that student ends (if someone else was signed in, they're out)."""
    error = _new_password_error(new, new2)
    if error:
        return error
    with _lock:
        resets = load(RESETS_FILE)
        entry = resets.get(_hash(code))
        users = load(USERS_FILE)
        if not entry or not _still_valid(entry) or entry["email"] not in users:
            return "This reset link doesn't work anymore (already used or older than 1 hour). Ask for a new one."
        resets.pop(_hash(code))                      # works once
        save(RESETS_FILE, resets)
        _set_password(users, entry["email"], new)
        save(USERS_FILE, users)
        end_all_sessions(entry["email"])
    return None
