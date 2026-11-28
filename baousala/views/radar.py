# views/radar.py
# Opportunity radar: the student signs in with Microsoft and writes their goals.
# Baousala reads the student's latest emails itself and shows ONLY the ones that match their goals,
# sorted by deadline. (If Microsoft sign-in isn't set up, the student can still paste emails.)

from datetime import date

import streamlit as st

import helpers
import ui

ui.page_header("Opportunities", "Opportunity radar",
               "Sign in with your AUI Microsoft account and tell Baousala your goals. "
               "It reads your latest emails and shows you only the ones that matter to you, sorted by deadline.")

if not helpers.ai_is_ready():
    st.warning("The AI isn't set up yet: add your key and model ID to `.streamlit/secrets.toml`.")
    st.stop()

DAYS, LIMIT = 14, 50          # how far back we read, and how many emails at most
signed_in = helpers.microsoft_ready() and st.user.is_logged_in

# ---- Step 1: the student's account ----
st.subheader("1. Your AUI account")
if not helpers.microsoft_ready():
    st.info("“Sign in with Microsoft” isn't set up yet (see `docs/MICROSOFT_LOGIN.md`). "
            "Meanwhile you can paste emails in step 3.")
elif not signed_in:
    st.write("Sign in with your AUI Microsoft account. You type your password on Microsoft's page, never here. "
             "Baousala can only **read** your emails, and only while you are signed in.")
    if st.button("Sign in with Microsoft", icon=":material/login:", type="primary"):
        st.login("microsoft")
else:
    full_name = st.user.get("name", "")
    name = full_name.split("<")[0].strip()
    student_id = helpers.student_id_from(full_name)
    with st.container(border=True, key="card_account"):
        left, right = st.columns([3, 1])
        left.markdown(f"**{name}**  \nStudent ID: {student_id or 'not found'} · {st.user.get('email', '')}")
        if right.button("Sign out", icon=":material/logout:", width="stretch"):
            for key in ["events", "radar_source"]:
                st.session_state.pop(key, None)
            st.logout()

# ---- Step 2: goals (kept only in this browser tab) ----
st.subheader("2. Your goals and interests")
# Streamlit forgets a box's content when you leave the page, so we keep a copy in "goals"
# and put it back in the box when you come back.
if "goals_box" not in st.session_state:
    st.session_state.goals_box = st.session_state.get("goals", "")
goals = st.text_area("One per line", key="goals_box", height=110,
                     placeholder="Go on exchange abroad\nStart a startup\nGet better at calculus")
st.session_state.goals = goals

# ---- The AI rules: read SEVERAL emails at once (faster than one by one) ----
INSTRUCTIONS = """
You read numbered university emails for a student at Al Akhawayn University (AUI).
For EACH email, decide if it matches at least one of the student's goals, and pull out the key facts.
Only real opportunities count (events, workshops, programs, applications, jobs, competitions, deadlines).
Answer ONLY with a JSON list, one object per email, in the same order, each in exactly this shape:
{
  "id": the email number,
  "title": "short name of the event or opportunity",
  "matches": true or false,
  "matched_goal": "which goal it matches, or empty",
  "why": "one short sentence explaining why it matches or not",
  "event_date": "YYYY-MM-DD or empty",
  "start_time": "HH:MM (24h) or empty",
  "end_time": "HH:MM (24h) or empty",
  "deadline": "YYYY-MM-DD or empty (application or registration deadline)",
  "location": "where it happens, or empty",
  "organizer": "office or club that sends it, or empty"
}
Only use facts written in the emails. If something isn't in an email, leave it empty.
"""


def analyze(emails, goals):
    """emails = list of dicts with at least 'text'. Returns the same emails with the AI's answers added."""
    results = []
    progress = st.progress(0.0, text="Reading your emails…")
    batch_size = 8
    for start in range(0, len(emails), batch_size):
        batch = emails[start:start + batch_size]
        numbered = "\n\n".join(f"=== EMAIL {i} ===\n{e['text']}" for i, e in enumerate(batch, start=1))
        prompt = f"Today is {date.today().isoformat()}.\n\nSTUDENT'S GOALS:\n{goals}\n\n{numbered}"
        answers = helpers.ask_ai(prompt, instructions=INSTRUCTIONS, want_json=True, timeout=60000)
        if isinstance(answers, dict):          # sometimes the AI wraps the list in an object
            answers = next((v for v in answers.values() if isinstance(v, list)), [answers])
        for answer in answers or []:
            try:
                email = batch[int(answer.get("id", 0)) - 1]
            except (ValueError, IndexError, TypeError):
                continue
            results.append({**email, **answer})
        done = min(start + batch_size, len(emails))
        progress.progress(done / len(emails), text=f"Read {done} of {len(emails)} emails")
    progress.empty()
    return results


# ---- Step 3: find the opportunities ----
st.subheader("3. Find your opportunities")
if signed_in:
    agree = st.checkbox(f"I agree that my emails from the last {DAYS} days (max {LIMIT}) are sent to Google's "
                        "Gemini AI (free version) to find the ones that match my goals. Baousala saves nothing, "
                        "but Google may use free-version requests to improve its products.")
    if st.button("Find my opportunities", type="primary", icon=":material/radar:", disabled=not agree):
        if not goals.strip():
            st.error("Write at least one goal first.")
        else:
            try:
                token = st.user.tokens["access"]
                with st.spinner("Reading your inbox…"):
                    inbox = helpers.fetch_inbox(token, days=DAYS, limit=LIMIT)
            except Exception as error:
                st.error(f"Couldn't read your emails: {error}")
                inbox = None
            if inbox is not None and not inbox:
                st.info(f"No emails in the last {DAYS} days.")
            elif inbox:
                for e in inbox:
                    e["text"] = f"From: {e['sender']}\nDate: {e['date']}\nSubject: {e['subject']}\n\n{e['body']}"
                st.session_state.events = analyze(inbox, goals)
                st.session_state.radar_source = "inbox"

# Plan B: paste emails (always available)
with st.expander("Or paste emails yourself", expanded=not signed_in):
    st.caption("Put a line with only `---` between two emails.")
    pasted = st.text_area("Emails", height=200,
                          placeholder="Subject: ...\nThe first email...\n---\nSubject: ...\nThe second email...")
    if st.button("Scan pasted emails", icon=":material/radar:"):
        texts = [t.strip() for t in pasted.split("\n---") if t.strip()]
        if not goals.strip():
            st.error("Write at least one goal first.")
        elif not texts:
            st.error("Paste at least one email first.")
        else:
            st.session_state.events = analyze([{"text": t} for t in texts], goals)
            st.session_state.radar_source = "pasted"


# ---- Step 4: show ONLY what matches the goals ----
def sort_key(event):
    """Sort by deadline first; if there's no deadline, use the event date; empty dates go last."""
    return event.get("deadline") or event.get("event_date") or "9999-12-31"


def days_left(text_date):
    try:
        return (date.fromisoformat(text_date) - date.today()).days
    except (ValueError, TypeError):
        return None


events = st.session_state.get("events", [])
if events:
    matching = sorted([e for e in events if e.get("matches")], key=sort_key)
    others = [e for e in events if not e.get("matches")]
    ui.section("For you", f"{len(matching)} opportunit{'y' if len(matching) == 1 else 'ies'} "
                          f"in {len(events)} emails")
    if not matching:
        st.info("None of these emails match your goals. Try adding more goals.")

    for event in matching:
        with st.container(border=True, key=f"card_event_{events.index(event)}"):
            st.markdown(f'<div class="bz-card-title">{event.get("title") or event.get("subject", "Untitled")}</div>',
                        unsafe_allow_html=True)
            if event.get("matched_goal"):
                st.markdown(f"🎯 Matches your goal: **{event['matched_goal']}**")
            st.caption(event.get("why", ""))
            details = []
            if event.get("deadline"):
                left = days_left(event["deadline"])
                if left is not None and left < 0:
                    details.append(f"⛔ Deadline passed ({event['deadline']})")
                elif left is not None:
                    details.append(f"⏰ Deadline {event['deadline']} (in {left} days)")
                else:
                    details.append(f"⏰ Deadline {event['deadline']}")
            if event.get("event_date"):
                when = event["event_date"]
                if event.get("start_time"):
                    when += f" at {event['start_time']}" + (f"–{event['end_time']}" if event.get("end_time") else "")
                details.append(f"📅 {when}")
            if event.get("location"):
                details.append(f"📍 {event['location']}")
            if event.get("organizer"):
                details.append(f"🏛️ {event['organizer']}")
            if event.get("sender"):
                details.append(f"✉️ {event['sender']} · received {event.get('date', '')}")
            st.markdown("  \n".join(details))
            if event.get("link"):
                st.link_button("Open in Outlook", event["link"], icon=":material/mail:")
            else:
                with st.expander("Original email"):
                    st.text(event.get("text", ""))

    if matching:
        st.page_link("views/schedule.py", label="Check these events against my class schedule",
                     icon=":material/event_busy:")
    if others:
        with st.expander(f"{len(others)} other emails didn't match your goals"):
            for event in others:
                st.markdown(f"- {event.get('title') or event.get('subject', '')}")
