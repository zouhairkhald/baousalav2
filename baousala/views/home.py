# views/home.py
# The welcome page: big banner, key numbers, the features, how it works, and the privacy promise.

import streamlit as st
from google import genai

import helpers
import ui

ui.hero("Al Akhawayn University · Student compass",
        "Baousala", "The AI compass for student life at AUI. Find the right office, never miss an opportunity, "
        "and make your voice heard: in English, French or Arabic.", arabic="بوصلة")

# Two main buttons under the banner
b1, b2, _ = st.columns([1, 1, 2])
b1.page_link("views/ask.py", label="Ask a question", icon=":material/chat:")
b2.page_link("views/radar.py", label="Find opportunities", icon=":material/radar:")

# Key numbers, counted from our real data files
offices = helpers.load_offices()
if offices is not None:
    n_professors = int((offices["type"] == "professor").sum())
    n_places = len(offices) - n_professors
    ui.stats([(n_places, "offices, services and restaurants"), (n_professors, "professors in the directory"),
              (3, "languages: English, French, Arabic"), ("24/7", "emergency numbers, one tap away")])

# ---- The features ----
ui.section("What Baousala does", "One place that knows AUI for you")
features = [
    ("views/ask.py", "💬", "Ask Baousala",
     "Describe your problem in your own words. Get the right office, where it is, and how to contact it."),
    ("views/radar.py", "📡", "Opportunity radar",
     "Tell us your goals, paste your announcement emails, and keep only what matters, sorted by deadline."),
    ("views/schedule.py", "🗓️", "Schedule check",
     "Add your classes once. Baousala warns you when an event clashes with one of them."),
    ("views/speak_up.py", "📣", "Speak up",
     "Report a problem or suggest an idea, anonymously if you want, and follow its status."),
    ("views/safety.py", "🚑", "Safety",
     "Someone sick or injured? Campus security's number and what to do. Always call first."),
    ("views/campus_map.py", "🗺️", "Campus map",
     "Find buildings, offices and professors' offices on the campus map."),
]
for row_start in (0, 3):
    columns = st.columns(3)
    for column, (page, icon, title, text) in zip(columns, features[row_start:row_start + 3]):
        with column:
            with st.container(border=True, key=f"card_{title.replace(' ', '_')}"):
                ui.card_text(icon, title, text)
                st.page_link(page, label="Open", icon=":material/arrow_forward:")

# ---- How it works (the demo story from our pitch) ----
ui.section("How it works", "A student who wants to go abroad")
ui.steps([
    ("Set a goal", "She tells Baousala: “I want to go on exchange.”"),
    ("Scan the inbox", "Baousala reads the announcements and spots the OIP info session and its deadline."),
    ("Check the schedule", "It warns her that the session clashes with one of her classes."),
    ("Show the way", "It shows where OIP is and how to contact the right person."),
])

ui.promise("Your data belongs to you. Not AUI. Not us.",
           "Your goals, timetable and conversations stay in your browser tab and are never saved. "
           "Reports can be anonymous, no health details are stored, and one tap deletes everything.")

# ---- For the team: setup status (hidden in an expander so students don't see it first) ----
with st.expander("For the team: setup status and AI connection"):
    checks = [
        ("AI key and model ID (`.streamlit/secrets.toml`)", helpers.ai_is_ready()),
        ("Office directory (`data/offices.csv`)", offices is not None),
        ("Building GPS coordinates (`data/buildings.csv`)", helpers.load_buildings() is not None),
        ("Security contact and steps (`data/safety.md`)", helpers.SAFETY_FILE.exists()),
    ]
    for label, ok in checks:
        st.markdown(f"{'✅' if ok else '⏳'} {label}")
    if st.button("List the model IDs my key can use"):
        try:
            key = st.secrets["GEMINI_API_KEY"]
            names = [m.name.replace("models/", "") for m in genai.Client(api_key=key).models.list()
                     if "generateContent" in (m.supported_actions or [])]
            st.code("\n".join(names), language="text")
        except Exception as error:
            st.error(f"Connection failed: {error}")
