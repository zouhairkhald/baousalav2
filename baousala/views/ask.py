# views/ask.py
# Ask Baousala: the student describes a problem, the AI says which office
# handles it, where it is and how to contact it. It never writes ready-made emails for the student.
# The AI may ONLY use our office directory (data/offices.csv).

import streamlit as st

import helpers
import ui

ui.page_header("Find your way", "Ask Baousala", "Describe your problem in your own words, in English, French or Arabic. "
               "Baousala tells you which office can help, where it is, and how to contact it.")

# 1. We need the office directory. Without it the AI would have to guess, so we stop.
offices = helpers.load_offices()
if offices is None:
    helpers.waiting_for_data(helpers.OFFICES_FILE, helpers.OFFICE_COLUMNS)
    st.stop()
if not helpers.ai_is_ready():
    st.warning("The AI isn't set up yet: add your key and model ID to `.streamlit/secrets.toml`.")
    st.stop()

# 2. Which part of the directory do we send? The 199 professors make the text 6 times longer,
#    so we only include them when the question seems to be about a professor.
SHORT_WORDS = ["dr", "prof", "pr"]            # must be the whole word ("dr", not "drink")
LONG_WORDS = ["professor", "doctor", "teacher", "instructor", "lecturer", "office hours", "faculty",
              "advisor", "adviser", "professeur", "enseignant", "أستاذ", "استاذ", "دكتور"]   # can be inside a word


def directory_for(text):
    """Return the directory (as CSV text) to send to the AI for this conversation."""
    lower = text.lower()
    words = lower.replace(".", " ").replace(",", " ").replace("?", " ").split()
    wants_professors = any(w in words for w in SHORT_WORDS) or any(w in lower for w in LONG_WORDS)
    if not wants_professors:
        # Also include professors if a professor's last name appears in the text.
        for name in offices[offices["type"] == "professor"]["name"]:
            if name.split()[-1].lower() in words:
                wants_professors = True
                break
    rows = offices if wants_professors else offices[offices["type"] != "professor"]
    return rows.to_csv(index=False)


# 3. The rules we give the AI. The directory is pasted in as text at the end.
INSTRUCTIONS = """
You are Baousala, a friendly assistant for students at Al Akhawayn University in Ifrane (AUI).
A student tells you about a problem. Using ONLY the office directory below:
1. Say which office (or professor) can help, and why, in one or two sentences.
2. Say where it is: building and room.
3. Give the contact details exactly as written in the directory (email, phone, hours, website), and say
   what the student should do next (go there, call, or send an email).

Rules:
- Language: look at the language of the student's LAST message and reply in that language:
  English → English. French → French. Arabic → Modern Standard Arabic. Moroccan Darija (in Arabic or Latin
  letters, e.g. "fin kayn", "bghit") → Modern Standard Arabic. Never reply in Darija. Office names may stay in English.
- NEVER write an email, a message or a letter for the student to copy and paste (no drafts, no templates,
  no subject lines). Only explain the solution: which office, where it is, how to contact it, what to do.
- Never invent offices, people, rooms, emails or phone numbers. If nothing in the directory
  fits, say you couldn't find the right office in your directory.
- If a field is empty in the directory (for example no building or no email), say that
  information isn't in Baousala yet. Never guess it. Mention opening hours, websites and notes when useful.
- Use the office name exactly as it is written in the directory.
- If someone is sick, injured or in danger, tell them first to call campus security right away
  and to open the Safety page in Baousala.
- If the student says they are struggling (stress, health, feeling low), answer kindly and point
  them to the right support office from the directory. Don't ask for personal or health details.
- Only help with questions about AUI and student life at AUI (offices, services, professors, campus life,
  safety, administrative steps). If a question has nothing to do with AUI (for example homework, essays, code,
  sports results, general knowledge), do not answer it: politely say, in the student's language, that Baousala
  only helps with AUI matters, and suggest one thing they could ask instead. Greetings and thanks are fine.
- Keep answers short and clear.

OFFICE DIRECTORY (CSV):
"""

# 4. The chat history lives only in this browser tab (st.session_state). It is never saved.
if "chat" not in st.session_state:
    st.session_state.chat = []

AVATARS = {"user": ":material/person:", "assistant": str(helpers.APP_FOLDER / "assets" / "icon.svg")}  # compass logo

for message in st.session_state.chat:
    with st.chat_message(message["role"], avatar=AVATARS[message["role"]]):
        st.markdown(message["content"])

question = st.chat_input("Example: I lost my student card, what do I do?")

# When the chat is empty, show example questions the student can click.
if not st.session_state.chat and not question:
    examples_box = st.empty()   # a box we can empty once a question is chosen
    with examples_box.container():
        st.markdown("**Try one of these:**")
        examples = ["I lost my student card, what do I do?", "Where is the Office of International Programs?",
                    "J'ai besoin d'un relevé de notes", "أين يوجد المركز الصحي؟"]
        columns = st.columns(len(examples))
        for column, example in zip(columns, examples):
            if column.button(example, width="stretch"):
                question = example   # use it as if the student had typed it
    if question:
        examples_box.empty()        # hide the examples

if question:
    st.session_state.chat.append({"role": "user", "content": question})
    with st.chat_message("user", avatar=AVATARS["user"]):
        st.markdown(question)

    # Build one long text: the last few messages + the new question.
    conversation = ""
    for message in st.session_state.chat[-6:]:
        speaker = "Student" if message["role"] == "user" else "Baousala"
        conversation += f"{speaker}: {message['content']}\n\n"
    conversation += "Baousala:"

    with st.chat_message("assistant", avatar=AVATARS["assistant"]):
        instructions = INSTRUCTIONS + directory_for(conversation)
        try:
            # st.write_stream shows the answer word by word while the AI writes it.
            answer = st.write_stream(helpers.ask_ai_stream(conversation, instructions))
        except Exception as error:
            st.error(helpers.explain_error(error))
            answer = None
        if answer:
            st.session_state.chat.append({"role": "assistant", "content": answer})

# 5. Under the last answer: which offices did the AI name? Show them on the map + email button.
if st.session_state.chat and st.session_state.chat[-1]["role"] == "assistant":
    last_answer = st.session_state.chat[-1]["content"].lower()
    found = []
    for _, office in offices.iterrows():
        if office["name"] and office["name"].lower() in last_answer:
            found.append(office)

    if found:
        office = found[0]
        st.divider()
        place = ", ".join(x for x in [office["building"], office["room"]] if x)
        st.markdown(f"**{office['name']}** · {place or 'location not added yet'}")
        if office["email"]:
            first_email = office["email"].split(";")[0].strip()
            st.link_button(f"Email {first_email}", f"mailto:{first_email}",
                           icon=":material/mail:")
        buildings = helpers.load_buildings()
        if buildings is not None and office["building"] in list(buildings["building"]):
            helpers.show_buildings_on_map(buildings, highlight=office["building"],
                                          height=300, key="ask_map")
        else:
            st.caption("This building isn't on the map yet (`data/buildings.csv`).")

if st.session_state.chat:
    if st.button("Clear conversation", icon=":material/delete:"):
        st.session_state.chat = []
        st.rerun()
