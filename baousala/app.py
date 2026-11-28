# app.py
# The starting file. Run it with:   py -m streamlit run app.py
# It sets up the look, asks the student to log in (or sign up), then shows the top menu,
# the emergency strip, the page the student picked, and the footer.

from pathlib import Path

import streamlit as st

import accounts
import auth
import ui

ASSETS = Path(__file__).parent / "assets"   # folder with the logo files

st.set_page_config(page_title="Baousala · AUI student compass", page_icon="🧭", layout="wide")
ui.apply_style()
st.logo(str(ASSETS / "logo.svg"), icon_image=str(ASSETS / "icon.svg"), size="large")
ui.emergency_strip()     # shown even before logging in: safety first

# Log in / sign up first. Nothing below runs until the student is signed in.
auth.require_login()
account = st.session_state.account

# The menu: each st.Page points to one file in the "views" folder.
home = st.Page("views/home.py", title="Home", icon=":material/explore:", default=True)
ask = st.Page("views/ask.py", title="Ask Baousala", icon=":material/chat:")
campus_map = st.Page("views/campus_map.py", title="Campus map", icon=":material/map:")
radar = st.Page("views/radar.py", title="Opportunity radar", icon=":material/radar:")
schedule = st.Page("views/schedule.py", title="Schedule check", icon=":material/event_busy:")
speak_up = st.Page("views/speak_up.py", title="Speak up", icon=":material/campaign:")
safety = st.Page("views/safety.py", title="Safety", icon=":material/emergency:")
change_password = st.Page("views/account.py", title="Change password", icon=":material/password:")

# position="top" puts the menu in a bar across the top, like university websites.
# "Account" becomes a small drop-down menu (later: the profile page goes there too).
menu = st.navigation({"": [home, ask, radar, schedule, speak_up, campus_map, safety],
                      "Account": [change_password]}, position="top")

if st.session_state.pop("just_deleted", False):
    st.toast("Done. Everything about you was deleted.")
menu.run()

# ---- Footer: shown under every page ----
st.markdown('<div class="bz-footer"></div>', unsafe_allow_html=True)
left, middle, right = st.columns([2.2, 1, 1])
with left:
    st.caption(f"Signed in as **{account['name']}** ({account['student_id']}) · "
               "**Your data belongs to you.** Your goals, timetable and chats stay in this browser tab only. "
               "· Baousala, neoCedrus Hackathon 2026")
with middle:
    if st.button("Log out", icon=":material/logout:", width="stretch"):
        auth.log_out()
        st.rerun()
    with st.popover("Delete my account", icon=":material/person_remove:", width="stretch"):
        st.write("This deletes your Baousala account (name, student ID, email, password). It cannot be undone.")
        if st.button("Yes, delete my account", type="primary"):
            accounts.delete_account(account["email"])
            auth.log_out()
            st.rerun()
with right:
    if st.button("Delete all my data", icon=":material/delete:", width="stretch"):
        for name in ["goals", "events", "timetable", "timetable_base", "manual_events", "chat",
                     "my_report_ids", "upvoted", "tt_editor", "goals_box", "radar_source"]:
            st.session_state.pop(name, None)
        st.session_state.just_deleted = True
        st.rerun()   # start the page again, now without the deleted data
