# views/speak_up.py
# Speak up: report a problem or suggest an idea. Each message goes to the right
# place, gets a status (Received / In progress / Fixed), and suggestions can be upvoted.
# Before saving, the AI checks the message is respectful.

from datetime import datetime

import pandas as pd
import streamlit as st

import helpers
import ui

ui.page_header("Your voice", "Speak up", "Report a problem or suggest an idea. You can stay anonymous, "
               "and Baousala keeps every message respectful.")

REPORT_PLACES = ["Dining services", "Library", "An office or department", "A public space", "Other"]
SUGGESTION_TYPES = ["Event idea", "Trip idea", "Correction", "Improvement",
                    "A policy that doesn't make sense", "Other"]
STATUSES = ["Received", "In progress", "Fixed"]

if "my_report_ids" not in st.session_state:
    st.session_state.my_report_ids = []
if "upvoted" not in st.session_state:
    st.session_state.upvoted = []


# ---- Reading and saving the reports file ----
def load_reports():
    if not helpers.REPORTS_FILE.exists():
        return pd.DataFrame(columns=helpers.REPORT_COLUMNS)
    table = pd.read_csv(helpers.REPORTS_FILE, dtype=str).fillna("")
    table["id"] = table["id"].astype(int)
    table["upvotes"] = table["upvotes"].astype(int)
    return table


def save_reports(table):
    helpers.DATA_FOLDER.mkdir(exist_ok=True)
    table.to_csv(helpers.REPORTS_FILE, index=False)


# ---- The AI respect filter ----
RESPECT_RULES = """
You check messages that students send to university offices at Al Akhawayn University.
Criticism and complaints are fine, even strong ones. What is NOT allowed: insults, swearing,
threats, mocking or attacking a named person, discrimination.
The message may be in English, French, Arabic or Moroccan Darija.
Answer ONLY with JSON: {"respectful": true or false,
"reason": "one short sentence, empty if respectful",
"rewrite": "a respectful version that keeps the same complaint, empty if respectful"}
"""


def is_respectful(text):
    """Returns (True, None) if OK, (False, result) if not, or (None, None) if the check failed."""
    result = helpers.ask_ai(f"MESSAGE:\n{text}", instructions=RESPECT_RULES, want_json=True)
    if result is None:
        return None, None
    if result.get("respectful"):
        return True, None
    return False, result


def submit(kind, category, where, message, anonymous, name):
    """Check the message, then save it as a new row in reports.csv."""
    if not message.strip():
        st.error("Write your message first.")
        return
    with st.spinner("Checking your message..."):
        ok, result = is_respectful(message)
    if ok is None:
        st.error("We couldn't check your message, so it wasn't sent. Try again in a minute.")
        return
    if not ok:
        st.warning(f"**Please rephrase.** {result.get('reason', '')}")
        if result.get("rewrite"):
            st.markdown("A respectful version you can copy, change and send:")
            st.code(result["rewrite"], language="text", wrap_lines=True)
        return

    reports = load_reports()
    new_id = int(reports["id"].max()) + 1 if len(reports) > 0 else 1
    new_row = {
        "id": new_id,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "kind": kind,
        "category": category,
        "where": where,
        "message": message.strip(),
        "anonymous": "yes" if anonymous else "no",
        "name": "" if anonymous else name.strip(),   # anonymous = the name is never saved
        "status": "Received",
        "upvotes": 0,
    }
    reports = pd.concat([reports, pd.DataFrame([new_row])], ignore_index=True)
    save_reports(reports)
    st.session_state.my_report_ids.append(new_id)
    if kind == "Report":
        sent = f"Sent to **{category}**."
    else:
        sent = f"Your suggestion (**{category}**) is posted. Other students can upvote it."
    st.success(f"{sent} Your number is **#{new_id}**. Follow its status in the *Track* tab.")


report_tab, suggest_tab, track_tab, office_tab = st.tabs(
    ["Report a problem", "Suggest an idea", "Track & upvote", "Office view (demo)"])

# ---- Tab 1: report a problem ----
with report_tab:
    with st.form("report_form"):
        category = st.selectbox("Where is the problem?", REPORT_PLACES)
        where = st.text_input("Which one exactly? (optional)", placeholder="e.g. the 2nd floor, the main restaurant")
        message = st.text_area("What's the problem?", height=120)
        anonymous = st.checkbox("Send anonymously (the office won't see your name)", value=True)
        name = st.text_input("Your name (only if not anonymous)")
        if st.form_submit_button("Send report", type="primary"):
            submit("Report", category, where, message, anonymous, name)

# ---- Tab 2: suggest an idea ----
with suggest_tab:
    with st.form("suggest_form"):
        category = st.selectbox("What kind of suggestion?", SUGGESTION_TYPES)
        where = st.text_input("For which office or place? (optional)")
        message = st.text_area("Your idea", height=120)
        anonymous = st.checkbox("Send anonymously", value=True)
        name = st.text_input("Your name (only if not anonymous)")
        if st.form_submit_button("Send suggestion", type="primary"):
            submit("Suggestion", category, where, message, anonymous, name)

# ---- Tab 3: follow the status + upvote suggestions ----
STATUS_ICON = {"Received": "📨", "In progress": "🛠️", "Fixed": "✅"}

with track_tab:
    reports = load_reports()
    if len(reports) == 0:
        st.info("Nothing has been sent yet.")
    else:
        only_mine = st.toggle("Show only what I sent")
        if only_mine:
            reports = reports[reports["id"].isin(st.session_state.my_report_ids)]
        # Suggestions with the most upvotes first, then the newest.
        reports = reports.sort_values(["upvotes", "id"], ascending=[False, False])

        for _, r in reports.iterrows():
            with st.container(border=True):
                left, right = st.columns([5, 1])
                with left:
                    who = "Anonymous" if r["anonymous"] == "yes" else r["name"] or "Student"
                    place = r["category"] + (f" · {r['where']}" if r["where"] else "")
                    st.markdown(f"**#{r['id']} · {r['kind']}** · {place}")
                    st.write(r["message"])
                    st.caption(f"{STATUS_ICON.get(r['status'], '')} {r['status']} · {r['date']} · {who}")
                with right:
                    if r["kind"] == "Suggestion":
                        already = int(r["id"]) in st.session_state.upvoted
                        if st.button(f"👍 {r['upvotes']}", key=f"up_{r['id']}", disabled=already):
                            table = load_reports()
                            table.loc[table["id"] == r["id"], "upvotes"] += 1
                            save_reports(table)
                            st.session_state.upvoted.append(int(r["id"]))
                            st.rerun()

# ---- Tab 4: what the office sees (for the demo) ----
with office_tab:
    st.caption("This shows what a department would see and do. In the real app, only staff "
               "of that department would have access. Names of anonymous senders are never stored.")
    reports = load_reports()
    if len(reports) == 0:
        st.info("Nothing has been sent yet.")
    else:
        department = st.selectbox("Department", sorted(reports["category"].unique()))
        for _, r in reports[reports["category"] == department].iterrows():
            with st.container(border=True):
                st.markdown(f"**#{r['id']} · {r['kind']}**" + (f" · {r['where']}" if r["where"] else ""))
                st.write(r["message"])
                new_status = st.selectbox("Status", STATUSES, index=STATUSES.index(r["status"]),
                                          key=f"status_{r['id']}")
                if new_status != r["status"]:
                    table = load_reports()
                    table.loc[table["id"] == r["id"], "status"] = new_status
                    save_reports(table)
                    st.rerun()
