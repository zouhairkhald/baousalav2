# helpers.py
# Small tools that several pages share: reading the data files,
# talking to the Gemini AI, and working with times.

import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

import folium
import pandas as pd
import requests
import streamlit as st
from google import genai
from google.genai import types
from streamlit_folium import st_folium

# ---------------------------------------------------------------
# 1. Where the data files live, and which columns each one needs
# ---------------------------------------------------------------
APP_FOLDER = Path(__file__).parent
DATA_FOLDER = APP_FOLDER / "data"

OFFICES_FILE = DATA_FOLDER / "offices.csv"
OFFICE_COLUMNS = ["name", "type", "building", "room", "email", "phone", "handles"]

BUILDINGS_FILE = DATA_FOLDER / "buildings.csv"
BUILDING_COLUMNS = ["building", "latitude", "longitude"]

SAFETY_FILE = DATA_FOLDER / "safety.md"

REPORTS_FILE = DATA_FOLDER / "reports.csv"
REPORT_COLUMNS = ["id", "date", "kind", "category", "where", "message",
                  "anonymous", "name", "status", "upvotes"]

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def load_csv(path, columns):
    """Read a CSV file. Returns a table (DataFrame), or None if the
    file is missing, empty, or doesn't have the right columns."""
    if not path.exists():
        return None
    table = pd.read_csv(path, dtype=str).fillna("")
    if len(table) == 0:
        return None
    missing = [c for c in columns if c not in table.columns]
    if missing:
        st.error(f"`{path.name}` is missing these columns: {', '.join(missing)}")
        return None
    return table


def load_offices():
    return load_csv(OFFICES_FILE, OFFICE_COLUMNS)


def load_buildings():
    table = load_csv(BUILDINGS_FILE, BUILDING_COLUMNS)
    if table is None:
        return None
    # GPS numbers are read as text, so turn them into real numbers.
    table["latitude"] = pd.to_numeric(table["latitude"], errors="coerce")
    table["longitude"] = pd.to_numeric(table["longitude"], errors="coerce")
    return table.dropna(subset=["latitude", "longitude"])


def waiting_for_data(file_path, columns=None):
    """Show a friendly message when a data file hasn't been added yet."""
    st.info(f"**Waiting for data.** This feature needs the file `data/{file_path.name}`.")
    if columns:
        st.markdown("It must have these columns (first row of the file):")
        st.code(",".join(columns), language="text")
    st.caption("See `data/README.md` for what goes in each column.")


# ---------------------------------------------------------------
# 2. Talking to the AI (Gemini)
# ---------------------------------------------------------------
def get_ai_settings():
    """Read the API key and model ID from .streamlit/secrets.toml.
    Returns (key, model), or (None, None) if they aren't filled in yet."""
    try:
        key = st.secrets["GEMINI_API_KEY"]
        model = st.secrets["GEMINI_MODEL"]
    except Exception:
        return None, None
    if key.startswith("PASTE") or model.startswith("PASTE") or not key or not model:
        return None, None
    return key, model


def ai_is_ready():
    key, model = get_ai_settings()
    return key is not None


@st.cache_resource
def get_client(key):
    """Create the connection to Google once and reuse it (faster than a new one every time).
    timeout=15000 means: give up on an answer after 15 seconds instead of waiting forever
    (a normal answer takes about 2 seconds)."""
    return genai.Client(api_key=key, http_options=types.HttpOptions(timeout=15000))


def models_to_try():
    """The order of tries: the main model, the main model once more (Google's servers are sometimes
    busy for a moment), then the backup model (if there is one in secrets.toml)."""
    key, model = get_ai_settings()
    models = [model, model]
    try:
        backup = st.secrets["GEMINI_BACKUP_MODEL"]
        if backup and backup != model:
            models.append(backup)
    except Exception:
        pass
    return models


def worth_retrying(error):
    """True if the error means "slow or busy" (then the backup model may work)."""
    message = str(error)
    return any(code in message for code in ["503", "UNAVAILABLE", "504", "DEADLINE_EXCEEDED",
                                            "timed out", "Timeout", "500", "INTERNAL"])


def make_settings(instructions, want_json=False, timeout=None):
    """The options we send with every AI request.
    thinking_budget=0 turns off the model's silent "thinking" step: for our short answers it
    was the main reason the chatbot was slow (about 33 seconds with thinking, about 5 without)."""
    return types.GenerateContentConfig(
        system_instruction=instructions or None,
        response_mime_type="application/json" if want_json else None,
        thinking_config=types.ThinkingConfig(thinking_budget=0),
        # Big requests (many emails at once) may need more than the normal 15 seconds.
        http_options=types.HttpOptions(timeout=timeout) if timeout else None,
    )


def explain_error(error):
    """Turn a technical error into a short message a student can understand."""
    message = str(error)
    if "429" in message or "RESOURCE_EXHAUSTED" in message:
        return "Too many AI requests right now (free-tier limit). Wait a minute and try again."
    if any(code in message for code in ["503", "UNAVAILABLE", "504", "DEADLINE", "timed out"]):
        return "Google's AI is very busy right now. Try again in a few seconds."
    if "API key" in message or "401" in message or "403" in message:
        return "Google refused the API key. Check `GEMINI_API_KEY` in `.streamlit/secrets.toml`."
    if "404" in message or "not found" in message.lower():
        return ("Google doesn't know this model ID. Copy the exact one from Google AI Studio "
                "into `GEMINI_MODEL` in `.streamlit/secrets.toml`.")
    return f"The AI request failed: {message}"


def ask_ai_stream(prompt, instructions=""):
    """Like ask_ai, but gives the answer piece by piece as it is written,
    so the student starts reading after a second instead of waiting for the whole answer.
    Use it with st.write_stream(...)."""
    key, model = get_ai_settings()
    client = get_client(key)
    models = models_to_try()
    for number, model in enumerate(models):
        started = False
        try:
            for piece in client.models.generate_content_stream(
                model=model, contents=prompt, config=make_settings(instructions)
            ):
                if piece.text:
                    started = True
                    yield piece.text
            return
        except Exception as error:
            # Try the backup model only if nothing was written yet and the error means "slow or busy".
            if started or number == len(models) - 1 or not worth_retrying(error):
                raise


def ask_ai(prompt, instructions="", want_json=False, timeout=None):
    """Send text to Gemini and return its answer as text.
    If want_json is True, the answer is turned into a Python dict.
    Returns None (and shows an error on the page) if something goes wrong."""
    key, model = get_ai_settings()
    if key is None:
        st.error("The AI isn't set up yet: add your key and model ID to "
                 "`.streamlit/secrets.toml`, then restart the app.")
        return None

    answer = None
    models = models_to_try()
    for number, model in enumerate(models):
        try:
            response = get_client(key).models.generate_content(
                model=model, contents=prompt, config=make_settings(instructions, want_json, timeout)
            )
            answer = response.text
            break
        except Exception as error:
            # Slow or busy? Try the backup model. Any other error: show it and stop.
            if number < len(models) - 1 and worth_retrying(error):
                continue
            st.error(explain_error(error))
            return None

    if answer is None:
        st.error("The AI sent back an empty answer. Try again.")
        return None
    if want_json:
        try:
            return json.loads(answer)
        except json.JSONDecodeError:
            st.error("The AI answer wasn't in the expected format. Try again.")
            return None
    return answer


# ---------------------------------------------------------------
# 3. Times: "14:30" -> 870 minutes after midnight
# ---------------------------------------------------------------
def time_to_minutes(t):
    """Turn a time ("14:30" text, or a time object) into minutes after midnight.
    Returns None if the time is empty or can't be read."""
    if t is None or t == "" or (isinstance(t, float) and pd.isna(t)):
        return None
    if isinstance(t, str):
        try:
            hours, minutes = t.strip().split(":")[:2]
            return int(hours) * 60 + int(minutes)
        except ValueError:
            return None
    return t.hour * 60 + t.minute


def minutes_to_text(m):
    """870 -> "14:30" """
    return f"{m // 60:02d}:{m % 60:02d}"


def times_overlap(start1, end1, start2, end2):
    """Do two time bars on a line overlap?
    They overlap when each one starts before the other one ends."""
    return start1 < end2 and start2 < end1


# ---------------------------------------------------------------
# 4. A small map that shows one or more buildings
# ---------------------------------------------------------------
def show_buildings_on_map(buildings, highlight=None, popups=None, height=450, key=None):
    """Draw the buildings on a map. `highlight` is a building name to show in orange.
    `popups` is an optional dict: building name -> extra text for its popup."""
    center = [buildings["latitude"].mean(), buildings["longitude"].mean()]
    if highlight is not None:
        row = buildings[buildings["building"] == highlight]
        if len(row) > 0:
            center = [row.iloc[0]["latitude"], row.iloc[0]["longitude"]]

    campus_map = folium.Map(location=center, zoom_start=17)
    for _, b in buildings.iterrows():
        text = f"<b>{b['building']}</b>"
        if popups and b["building"] in popups:
            text += "<br>" + popups[b["building"]]
        color = "orange" if b["building"] == highlight else "darkblue"
        folium.Marker(
            [b["latitude"], b["longitude"]],
            popup=folium.Popup(text, max_width=300),
            tooltip=b["building"],
            icon=folium.Icon(color=color, icon="info-sign"),
        ).add_to(campus_map)

    st_folium(campus_map, height=height, use_container_width=True,
              returned_objects=[], key=key)


# ---------------------------------------------------------------
# 5. Microsoft sign-in and the student's Outlook inbox (Opportunity radar)
# ---------------------------------------------------------------
def microsoft_ready():
    """True if 'Sign in with Microsoft' is set up in secrets.toml (see docs/MICROSOFT_LOGIN.md)."""
    try:
        client_id = st.secrets["auth"]["microsoft"]["client_id"]
    except Exception:
        return False
    return bool(client_id) and not client_id.startswith("PASTE")


def student_id_from(display_name):
    """AUI display names look like 'Firstname Lastname < 123456 >': return '123456' (or '' if there is none)."""
    match = re.search(r"<\s*(\d{4,})\s*>", display_name or "")
    return match.group(1) if match else ""


def fetch_inbox(access_token, days=14, limit=50):
    """Read the signed-in student's latest emails with Microsoft Graph (read-only).
    Returns a list of dicts: subject, sender, date, body, link. Raises an error if Microsoft refuses."""
    since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    response = requests.get(
        "https://graph.microsoft.com/v1.0/me/mailFolders/inbox/messages",
        headers={"Authorization": f"Bearer {access_token}",
                 "Prefer": 'outlook.body-content-type="text"'},   # plain text instead of HTML
        params={"$top": str(limit), "$orderby": "receivedDateTime desc",
                "$filter": f"receivedDateTime ge {since}",
                "$select": "subject,from,receivedDateTime,body,webLink"},
        timeout=30,
    )
    if response.status_code == 401:
        raise PermissionError("Your Microsoft session has expired. Sign out and sign in again.")
    if response.status_code == 403:
        raise PermissionError("Microsoft refused to share your emails (AUI may need to approve Baousala).")
    response.raise_for_status()
    emails = []
    for m in response.json().get("value", []):
        sender = (m.get("from") or {}).get("emailAddress", {})
        emails.append({
            "subject": m.get("subject") or "(no subject)",
            "sender": f"{sender.get('name', '')} <{sender.get('address', '')}>",
            "date": (m.get("receivedDateTime") or "")[:10],
            "body": re.sub(r"\n{3,}", "\n\n", (m.get("body") or {}).get("content", ""))[:6000],  # max 6000 letters
            "link": m.get("webLink", ""),
        })
    return emails
