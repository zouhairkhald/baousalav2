# auth.py
# The screens shown before entering Baousala (Log in, Sign up, Forgot password, Reset password)
# and the glue that keeps a student signed in between visits.
# The security logic itself (passwords, sessions, reset links) is in accounts.py.
#
# How staying signed in works (more in docs/learning/01-accounts.md):
#   1. Log in: accounts.create_session() makes a secret session code. We keep it in st.session_state (server memory).
#   2. The browser must keep that code in an httpOnly cookie. Streamlit can't create cookies, so we give the browser a
#      one-time "handoff" code, and the browser exchanges it at server.py (/api/session/start) for the cookie.
#   3. Next visit (refresh, new tab, next week): the browser sends the cookie when the page opens. We read it with
#      st.context.cookies and check it with accounts.check_session(), which also restarts the 30 days.
#      We also ask server.py to renew the cookie, so the browser keeps it 30 more days too.
#   4. Log out: accounts.end_session() deletes the session on the server immediately; then the browser deletes the
#      cookie (/api/session/end). Even if that last step fails, the old cookie no longer works.

import json
import secrets
from urllib.parse import urlparse

import streamlit as st
from streamlit_js_eval import streamlit_js_eval

import accounts
import ui

TERMS_FILE = accounts.DATA / "terms.md"
SAME_RESET_MESSAGE = ("If an account exists for this email, we've sent it a link to choose a new password. "
                      "The link works once and expires in 1 hour.")


# ---------------------------------------------------------------
# 1. Asking the browser to call server.py
# ---------------------------------------------------------------
def _call_server(route, key, body=None):
    """The browser sends a POST to /api/session/<route>. Returns "ok" or "failed",
    or None while the browser hasn't answered yet (we then ask again on the next page run, with the same key).
    It also removes the code that the old "Remember me" saved in the browser (localStorage), if any."""
    js = ("localStorage.removeItem('baousala_token'); "
          f"fetch('/api/session/{route}', {{method: 'POST', credentials: 'same-origin', "
          f"headers: {{'Content-Type': 'application/json'}}, body: JSON.stringify({json.dumps(body or {})})}})"
          ".then(r => r.ok ? 'ok' : 'failed').catch(() => 'failed')")
    return streamlit_js_eval(js_expressions=js, key=key)


def _browser_tasks():
    """Finish the cookie work that is waiting for the browser (each task is retried until the browser answers)."""
    handoff = st.session_state.get("pending_handoff")
    if handoff:
        answer = _call_server("start", f"start_{handoff[:8]}", {"code": handoff})
        if answer:
            st.session_state.pop("pending_handoff")
            st.session_state.cookie_failed = answer == "failed"
    if st.session_state.get("pending_refresh") and _call_server("refresh", "refresh"):
        st.session_state.pop("pending_refresh")
    removal = st.session_state.get("pending_cookie_removal")
    if removal and _call_server("end", f"end_{removal}"):
        st.session_state.pop("pending_cookie_removal")


# ---------------------------------------------------------------
# 2. Who is signed in?
# ---------------------------------------------------------------
def _start(email, session_code):
    st.session_state.session_code = session_code
    st.session_state.account = accounts.account_info(email)
    st.session_state.cookie_checked = True


def _sign_in(email):
    """After a correct login or a new account: new session, then the browser picks up its cookie."""
    session_code = accounts.create_session(email)
    _start(email, session_code)
    st.session_state.pending_handoff = accounts.new_handoff(session_code)
    for name in ("flash", "auth_view"):
        st.session_state.pop(name, None)
    st.rerun()


def _signed_in():
    """True if this visit belongs to a session that is still valid ON THE SERVER (checked on every page run,
    so logging out in another tab, changing the password elsewhere or deleting the account signs this tab out too)."""
    session_code = st.session_state.get("session_code")
    if session_code:
        email = accounts.check_session(session_code)
        if email:
            st.session_state.account = accounts.account_info(email)
            return True
        st.session_state.clear()
        st.session_state.cookie_checked = True
        st.session_state.flash = ("info", "You were signed out. Please log in again.")
        return False

    # A new visit: did the browser send a session cookie when it opened the page? (only checked once per visit:
    # st.context.cookies keeps what the browser sent at the start, even after we log out)
    if not st.session_state.get("cookie_checked"):
        st.session_state.cookie_checked = True
        cookie = st.context.cookies.get(accounts.COOKIE_NAME)
        if cookie:
            email = accounts.check_session(cookie)
            if email:
                _start(email, cookie)
                st.session_state.pending_refresh = True     # the browser keeps the cookie 30 more days
                return True
            st.session_state.pending_cookie_removal = "old"  # expired or ended: remove it from the browser
    return False


def require_login():
    """Show the log in / sign up screens until the student is signed in. Call it at the top of app.py."""
    _browser_tasks()
    reset_code = st.query_params.get("reset")
    if not reset_code and _signed_in():
        if st.session_state.pop("cookie_failed", False):
            st.warning("You're signed in, but this browser couldn't save it, so a refresh will sign you out. "
                       "Start the app with `py -m streamlit run server.py` to stay signed in.")
        return
    _screens(reset_code)
    st.stop()


def log_out():
    """End the session on the server right now, then let the browser delete its cookie."""
    session_code = st.session_state.get("session_code")
    if session_code:
        accounts.end_session(session_code)
    st.session_state.clear()
    st.session_state.cookie_checked = True
    st.session_state.pending_cookie_removal = secrets.token_hex(4)


# ---------------------------------------------------------------
# 3. The screens
# ---------------------------------------------------------------
@st.dialog("Terms of use and privacy notice", width="large")
def show_terms():
    st.markdown(TERMS_FILE.read_text(encoding="utf-8"))


def _go(view):
    """Switch screen (used by the "Sign up", "Log in", "Forgot password?" links)."""
    st.session_state.auth_view = view
    st.session_state.pop("flash", None)
    if "reset" in st.query_params:
        del st.query_params["reset"]


def _screens(reset_code):
    left, middle, right = st.columns([1, 2.2, 1])
    with middle:
        ui.hero("Al Akhawayn University · Student compass", "Baousala",
                "The AI compass for student life at AUI. Sign in to continue.", arabic="بوصلة")
        flash = st.session_state.get("flash")
        if flash:
            getattr(st, flash[0])(flash[1])      # e.g. st.success("Your password was changed...")
        if reset_code:
            _reset_screen(reset_code)
        else:
            screens = {"signup": _signup_screen, "forgot": _forgot_screen}
            screens.get(st.session_state.get("auth_view"), _login_screen)()


def _login_screen():
    st.subheader("Log in")
    with st.form("login"):
        login = st.text_input("AUI email or student ID")
        password = st.text_input("Password", type="password")
        st.caption(f"You stay signed in on this browser until you log out "
                   f"(or after {accounts.SESSION_DAYS} days without a visit).")
        if st.form_submit_button("Log in", type="primary", width="stretch"):
            email = accounts.check_login(login, password)
            if email:
                _sign_in(email)
            else:
                st.error("Wrong email/student ID or password.")
    left, right = st.columns(2)
    left.button("Forgot password?", type="tertiary", on_click=_go, args=("forgot",))
    right.button("Don't have an account? **Sign up**", type="tertiary", on_click=_go, args=("signup",))


def _signup_screen():
    st.subheader("Create your account")
    with st.form("signup"):
        name = st.text_input("Full name")
        student_id = st.text_input("Student ID", placeholder="e.g. 123456")
        email = st.text_input("AUI Outlook email", placeholder="firstname.lastname@aui.ma or X.Name@aui.ma")
        c1, c2 = st.columns(2)
        password = c1.text_input("Password", type="password")
        password2 = c2.text_input("Repeat the password", type="password")
        ui.password_meter("Password")
        agreed = st.checkbox("I have read and I accept the Terms of use and privacy notice")
        if st.form_submit_button("Create my account", type="primary", width="stretch"):
            error = accounts.create_account(name, student_id, email, password, password2, agreed)
            if error:
                st.error(error)
            else:
                _sign_in(email.strip().lower())
    if st.button("Read the Terms of use and privacy notice", icon=":material/description:"):
        show_terms()
    st.button("Already have an account? **Log in**", type="tertiary", on_click=_go, args=("login",))


def _forgot_screen():
    st.subheader("Forgot your password?")
    st.write("Enter your AUI email and we'll send you a link to choose a new password.")
    with st.form("forgot"):
        email = st.text_input("AUI email")
        if st.form_submit_button("Send me a reset link", type="primary", width="stretch"):
            code = accounts.request_reset(email)
            if code:
                _send_reset_link(email.strip().lower(), code)
            st.success(SAME_RESET_MESSAGE)     # the same answer whether the account exists or not
    st.button("Back to **Log in**", type="tertiary", on_click=_go, args=("login",))


def _app_address():
    """The address the student is using (e.g. http://localhost:8501/), to build the reset link."""
    url = urlparse(st.context.url or "")
    return f"{url.scheme}://{url.netloc}/" if url.scheme and url.netloc else "http://localhost:8501/"


def _send_reset_link(email, code):
    link = f"{_app_address()}?reset={code}"
    # NO EMAIL SERVICE YET: for now the link is printed in the server console (the black window) so we can test.
    # When we have one (see docs/learning/01-accounts.md, "Sending real emails"), send `link` to `email` here instead.
    print(f"\n[Baousala] Password reset link for {email} (works once, valid 1 hour):\n{link}\n", flush=True)


def _reset_screen(code):
    st.subheader("Choose a new password")
    email = accounts.reset_email(code)
    if not email:
        st.error("This reset link doesn't work anymore: it was already used, or it's older than 1 hour.")
        st.button("Ask for a new link", type="primary", on_click=_go, args=("forgot",))
        return
    st.write(f"For the account **{email}**")
    with st.form("reset"):
        new = st.text_input("New password", type="password")
        new2 = st.text_input("Repeat the new password", type="password")
        ui.password_meter("New password")
        if st.form_submit_button("Save my new password", type="primary", width="stretch"):
            error = accounts.use_reset(code, new, new2)
            if error:
                st.error(error)
            else:
                _go("login")
                st.session_state.flash = ("success", "Your password was changed. Log in with your new password.")
                st.rerun()
