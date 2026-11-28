# views/schedule.py
# Schedule check: the student enters their class timetable, and Baousala warns
# them when an event (from the Opportunity radar, or added by hand) clashes with a class.
#
# The idea: turn every time into minutes after midnight (14:30 -> 870).
# Two time bars overlap when each one starts before the other one ends.

from datetime import date, time

import pandas as pd
import streamlit as st

import helpers
import ui

ui.page_header("Opportunities", "Schedule check", "Add your classes once. Baousala tells you when an event clashes with one of them.")

# ---- Step 1: the class timetable ----
st.subheader("1. Your classes")
st.caption("Click the empty row at the bottom of the table to add a class. "
           "One row per class meeting (a class on Monday and Wednesday = 2 rows).")

if "timetable" not in st.session_state:
    st.session_state.timetable = pd.DataFrame(
        {"Course": pd.Series(dtype="str"), "Day": pd.Series(dtype="str"),
         "Start": pd.Series(dtype="object"), "End": pd.Series(dtype="object")}
    )
# The table editor forgets its edits when you leave the page, so when you come back
# we start it again from the last saved timetable.
if "tt_editor" not in st.session_state:
    st.session_state.timetable_base = st.session_state.timetable.copy()

edited = st.data_editor(
    st.session_state.timetable_base,
    key="tt_editor",
    num_rows="dynamic",
    hide_index=True,
    width="stretch",
    column_config={
        "Course": st.column_config.TextColumn("Course", required=True),
        "Day": st.column_config.SelectboxColumn("Day", options=helpers.DAYS, required=True),
        "Start": st.column_config.TimeColumn("Start", format="HH:mm", step=300, required=True),
        "End": st.column_config.TimeColumn("End", format="HH:mm", step=300, required=True),
    },
)
st.session_state.timetable = edited

# ---- Step 2: the events to check ----
st.subheader("2. Events to check")

if "manual_events" not in st.session_state:
    st.session_state.manual_events = []

with st.expander("Add an event by hand"):
    with st.form("add_event", clear_on_submit=True):
        title = st.text_input("Event name")
        c1, c2, c3 = st.columns(3)
        day = c1.date_input("Date", value=date.today())
        start = c2.time_input("Starts", value=time(14, 0), step=300)
        end = c3.time_input("Ends", value=time(15, 0), step=300)
        if st.form_submit_button("Add event"):
            if not title:
                st.error("Give the event a name.")
            elif helpers.time_to_minutes(end) <= helpers.time_to_minutes(start):
                st.error("The event must end after it starts.")
            else:
                st.session_state.manual_events.append({
                    "title": title, "event_date": day.isoformat(),
                    "start_time": start.strftime("%H:%M"), "end_time": end.strftime("%H:%M"),
                })

# Events from the radar (only the matching ones that have a date and a start time) + hand-added ones.
radar_events = [e for e in st.session_state.get("events", [])
                if e.get("matches") and e.get("event_date") and e.get("start_time")]
all_events = radar_events + st.session_state.manual_events

if not all_events:
    st.info("No events yet. Scan emails in the Opportunity radar, or add an event by hand above.")
    st.stop()

# ---- Step 3: compare every event with every class ----
st.subheader("3. Result")

# Keep only complete class rows.
classes = []
for _, row in edited.iterrows():
    start = helpers.time_to_minutes(row["Start"])
    end = helpers.time_to_minutes(row["End"])
    if row["Course"] and row["Day"] in helpers.DAYS and start is not None and end is not None:
        classes.append({"course": row["Course"], "day": row["Day"], "start": start, "end": end})

if not classes:
    st.warning("Add at least one class to your timetable to check for clashes.")
    st.stop()

for event in all_events:
    try:
        event_day = date.fromisoformat(event["event_date"])
    except ValueError:
        continue
    day_name = helpers.DAYS[event_day.weekday()]  # weekday(): Monday = 0 ... Sunday = 6
    event_start = helpers.time_to_minutes(event["start_time"])
    event_end = helpers.time_to_minutes(event.get("end_time", ""))
    note = ""
    if event_start is None:
        continue
    if event_end is None or event_end <= event_start:
        event_end = event_start + 60
        note = " (end time not given, counted as 1 hour)"

    clashes = []
    for c in classes:
        if c["day"] == day_name and helpers.times_overlap(event_start, event_end, c["start"], c["end"]):
            clashes.append(c)

    when = (f"{day_name} {event_day.isoformat()}, "
            f"{helpers.minutes_to_text(event_start)}–{helpers.minutes_to_text(event_end)}{note}")
    if clashes:
        names = ", ".join(f"**{c['course']}** ({helpers.minutes_to_text(c['start'])}–"
                          f"{helpers.minutes_to_text(c['end'])})" for c in clashes)
        st.error(f"⚠️ **{event['title']}**: {when}  \nClashes with {names}")
    else:
        st.success(f"✅ **{event['title']}**: {when}  \nNo clash with your classes.")
