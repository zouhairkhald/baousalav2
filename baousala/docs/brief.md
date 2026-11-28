# Project brief: Baousala (Boussola) – neoCedrus Hackathon 2026

> **How to use this file:** paste it whole into Claude Code, or save it as `CLAUDE.md` in the project folder so Claude reads it automatically. It recaps everything decided so far about our hackathon project.

---

## 0. Instructions for Claude (read first)

- You are helping a team of **three beginner programmers**: first-year students at Al Akhawayn University (AUI) in Ifrane, Morocco. They are learning Python in an intro course (CSC1401) and have covered roughly if/else, loops, functions and lists. They have never built a website or used an API.
- **Explain everything simply and step by step.** The team wants to *understand* the code, not just receive it. For the schedule-conflict logic, give hints (for example "draw two time bars on a line and ask when they overlap") and let them write it themselves.
- **Hackathon rule:** the project must be built **from scratch during the hackathon** (Friday Nov 27, 8 PM to Sunday Nov 29). Before kickoff, only help with setup, learning the tools (tutorials) and preparing data. Don't write the project's code early. The team still needs to confirm with the organizers (neocedrus@aui.ma) whether AI coding assistants are allowed, and whether preparing data beforehand is OK.
- **Check current versions.** Library versions and Gemini model IDs change often, so check them before using them. Copy model IDs from Google AI Studio rather than from old tutorials.
- **Use only sample or fake data** in the prototype. The free Gemini tier may use requests to improve Google's products, so never send real students' personal information.
- Keep the scope realistic for beginners. Aim to have **Ask Boussola, the Opportunity radar and Speak up working live**, and show the rest as mockups if time runs out.

---

## 1. The hackathon

- **Organizer:** neoCedrus, a student-led software development unit at AUI. Contact: neocedrus@aui.ma
- **Theme:** **Tech for Inclusivity**
- **Format:** teams of 3 design and build a project from scratch over the weekend: a web app, mobile app or desktop app.
- **Judging:** the idea counts as much as the code. Judges look at the full picture: innovative problem-solving, business viability, and solid engineering and design.
- **Dates:** Friday November 27 to Sunday November 29, 2026. **Kickoff Friday at 8:00 PM, Auditorium 4 (AUD 4).**
- **Open to:** the whole AUI community, all levels and majors, beginners welcome. Mentorship is offered.
- **Prizes:** 1st place 3,000 DHS · 2nd 2,100 DHS · 3rd 1,500 DHS
- **Registration:** a Microsoft Form, open until Tuesday November 24 at midnight. Two questions mattered most:
  - **Q10, Project idea:** describe the proposed project in detail (problem, why it matters, proposed solution, how it works, how it relates to the theme, main features, technologies if known, potential impact).
  - **Q11, Project presentation:** upload slides introducing the idea and the proposed prototype (problem, solution, main features, how the prototype will work).

## 2. The team

- Zouhair Khaldoune, Rayan Khalis, Ait Si Hmid Ahmed. All three are beginners.
- Suggested split: one **builder** (makes it work, following tutorials and getting help), one **designer** (slides, logo, mockups of future features), one **researcher/pitcher** (tests the app with 3–5 real students on Saturday and brings their reactions into the pitch).

---

## 3. How we got to the idea (ideas explored and set aside)

We went through several rounds before choosing.

**Round 1 (Morocco-focused):**
- A Darija voice reader for people who can't read: you point your phone at a medicine box, prescription, official letter or bank SMS, and it explains it aloud in Darija.
- A follow-up tool for rural medical caravans: register patients offline, then send Darija voice reminders.
- A campus accessibility map for AUI.

**Round 2 (wider, with research):**
- Qra Lia ("read it for me"), a WhatsApp reader bot
- A Darija guide to social aid (RSU, AMO, direct aid, complaints)
- An Amazigh–Darija medical phrasebook for clinics and caravans (no AI needed)
- Moroccan Sign Language → text at public counters
- Autism first steps for parents
- A campus accessibility map
- A scam shield for parents and grandparents
- A digital "daret" (rotating savings group) for women
- Caravan follow-up

The recommendation then was to combine the reader and the scam shield into **"Hfidi" ("my grandchild")**.

**After "we're all beginners":** we re-ranked for beginners. The good fits were Hfidi as a **Telegram bot in Python** (WhatsApp's business setup is slow) and the phrasebook. We decided to skip sign language (needs machine learning), the daret (money and security), the social aid guide (risk of giving wrong official information) and the caravan tool (offline syncing is hard).

**Round 3 ("more creative, more helpful, something we still struggle with"):**
- Ishara: teach hearing people Moroccan Sign Language, like a Duolingo for sign language
- Wraqi: a voice and picture checklist of the administrative papers you need, based on Idarati
- Ktebli: Darija WhatsApp voice notes → text, for deaf people
- Fhemni: a study bridge that explains slides in Darija but keeps the English keywords
- Tlej map: icy or blocked campus paths in Ifrane winter

**Round 4 ("something that could be international"):**
- LostMeter: an anonymous "I'm lost / slow down" button for classrooms
- AltFix: automatically fixes website accessibility problems
- EasyRead: any document made simple, in your own language
- MyVoice board: a free communication board for people who can't speak, built from family photos

**Final choice:** the team member's own idea, an AUI campus assistant, which became **Boussola**.

**Background figures found during the research (with possible reuse):**
- Morocco's illiteracy rate was 24.8% in 2024: 38% in rural areas and 32.4% among women (HCP census).
- Disability prevalence was 8.7% in 2026.
- People aged 60+ were 13.8% of the population in 2024, more than 5 million.
- WhatsApp is used by 75% of Moroccans.
- Worldwide, 739 million adults lack basic literacy (UNESCO).
- 95.9% of the top one million homepages fail accessibility checks (WebAIM, Feb 2026).
- About 90% of deaf children have hearing parents.

---

## 4. The chosen project: Baousala / Boussola

- **Name:** Boussola (بوصلة, "compass"). The **cover slide currently spells it "Baousala"**, while Q10 and the other slides say "Boussola". The final spelling still needs to be decided.
- **Tagline:** "The AI compass for student life at AUI". **Closing line:** "No student left lost."

### The original idea, as our teammate described it
An AUI map or website with all the campus facilities, including every professor's office, plus an AI chatbot:
- The student describes the problem they face, and it tells them where to go on campus or whom to email.
- It makes students aware of the opportunities at AUI. Students get many emails every day and can't read them all, yet some events are very important and match their interests.
- It checks time conflicts between events and the student's class schedule.
- Example: students who want to go abroad on exchange get notified about OIP (Office of International Programs) and EEO office events.
- It knows deadlines, and the student's interests, goals, and what they struggle with in their studies, morally or physically.
- The data must be personal and not accessible by AUI (originally: "only by us, the creators").
- It knows the student's weak points so it can suggest events that help with them.

**Later additions requested:**
- A way to **report problems** with any department, dining services, any office or public space (library, etc.).
- **Security reports** when someone is sick or injured.
- A **suggestions** space for event ideas, trip ideas, corrections, improvements, and anything in AUI policy that seems unacceptable or illogical.

### Changes recommended and adopted (in the slides and Q10)
1. **Inclusivity framing (the theme):** at university, knowing where to go and which opportunities exist often depends on who you know. First-generation students, students from small towns and public schools, international students and students with disabilities miss out. Boussola gives everyone the same "insider knowledge" and a voice.
2. **Privacy promise changed** from "only the creators can see the data" to **"the data belongs to the student only, not AUI, not us."** No health or mental-health data is stored: under Morocco's Law 09-08, health data is sensitive, and processing it needs prior authorization from the CNDP. When a student says they're struggling, Boussola points them to the right support service in the moment, without saving it.
3. **Goals, not weaknesses:** ask what the student wants to improve ("get better at calculus", "go abroad", "start a startup") instead of storing their "weak points".
4. **Outlook integration needs approval from AUI IT,** so in the demo, students paste or forward emails. Direct Outlook integration goes on the roadmap.
5. **Speak up design:** each report goes to the right department, and the student sees its status (received / in progress / fixed). Other students can upvote the best suggestions. Reports can be anonymous to the office, and an AI filter keeps them respectful, so nobody can use the app to insult staff.
6. **Safety button:** one tap shows campus security's contact and what to do. It **never replaces calling for help** ("Always call first"). The real AUI security number still needs to be looked up; none is in the slides.
7. **Scope:** six features is a lot for beginners. Get three working live and show the rest as mockups.

### Final feature list
1. **Ask Boussola:** the student describes a problem in their own words (English, French or Darija). The assistant says which office to go to, shows it on the campus map, and gives the right contact with a ready-to-send email draft. Example: "I lost my student card" → the right office, where it is, and an email.
2. **Opportunity radar:** the student sets goals and interests (studying abroad, entrepreneurship, robotics, etc.). Boussola reads event announcements (pasted or forwarded), keeps only the matching ones, and sorts them by deadline. A student planning an exchange gets every OIP session and application deadline.
3. **Schedule check:** the student enters their class timetable, and Boussola warns them when an event clashes with a class.
4. **Speak up:** reports about dining, offices, the library or any public space, sent to the right department with status tracking. Plus suggestions (events, trips, corrections, improvements, policies that make no sense) with upvotes. Anonymous option, with an AI respect filter.
5. **Safety button:** someone sick or injured? One tap shows campus security's contact and the steps to follow. Always call first.
6. **Interactive campus map:** buildings, offices and professors' offices. Accessible routes for students with reduced mobility come next.

### Demo story (slide 5, "How it works")
A student who wants to go abroad:
1. **Set a goal:** she tells Boussola, "I want to go on exchange."
2. **Scan the inbox:** Boussola reads the announcements and spots the OIP info session and its deadline.
3. **Check the schedule:** it warns her that the session clashes with one of her classes.
4. **Show the way:** it shows the OIP office on the map, with a ready email to the right person.

---

## 5. Technical plan

### How it fits together
A student uses **one website, made with Python + Streamlit** (Streamlit turns a normal Python file into a web page with buttons, a chat box and forms). Inside it is the team's own logic (if/else, loops, functions). The website talks to three helpers:
- **Data files the team builds:** CSV files such as `offices.csv` and `reports.csv`
- **The AI:** the Gemini API (free tier)
- **The map:** the Folium library, with `streamlit-folium` to show it in Streamlit

### Stack
Python · Streamlit · an LLM API (Gemini) · a simple database or CSV files for reports and suggestions · Folium / Leaflet

### Feature by feature: what the team knows vs what's new
| Feature | Already known (CSC1401) | New | Difficulty |
|---|---|---|---|
| Schedule check | if/else, loops, comparing numbers | Writing times as numbers (14:30 → 870 minutes) | Easy: let them write it themselves |
| Safety button | if/else | One Streamlit button | Easy |
| Campus directory | Lists | Reading a CSV file | Easy |
| Speak up | Lists, functions | A Streamlit form that saves a row to a file | Easy–medium |
| Ask Boussola | Functions, strings | Sending text to the AI and reading its answer | Medium |
| Opportunity radar | Loops, if/else | The same AI call, in a loop over emails | Medium |
| Map | Lists | Folium plus each building's GPS coordinates | Medium |

**Key insight:** the AI call is simple. Build one long string (instructions + the office directory + the student's question), send it, and show the answer. That's about 15 lines.

**Where the team will need help:** installing packages, getting the API key working, the first AI errors (for example rate limits), and connecting the pieces together.

### Free AI key
- Get it from **Google AI Studio**. As of October 2026, the Gemini API free tier still covers several Flash models at $0 with no billing account.
- Copy the exact model ID from the console; model names change often.
- Free-tier requests may be used to improve Google's products, so **use sample data only**. In the pitch, say the real version would use a paid plan with stronger data protection.

---

## 6. Prep checklist (before Friday 8 PM, no project code)
1. **Everyone:** install Python + VS Code, then run `pip install streamlit google-genai folium streamlit-folium`.
2. **The builder:** do Streamlit's tutorial "Build a basic LLM chat app" (about an hour). It's basically the Ask Boussola feature.
3. Get a free Gemini API key from Google AI Studio.
4. **The non-coders:**
   - a spreadsheet of about 30 offices (name, building, room, email, what it handles)
   - the GPS coordinates of each building (right-click a spot in Google Maps)
   - 10 sample event emails with personal details removed
   - AUI security's real contact
5. **Ask neoCedrus:** are AI coding assistants allowed, and is preparing data and learning tools beforehand OK?

## 7. Weekend plan
- **Friday night:** a Streamlit page where the AI answers one question.
- **Saturday:** the directory, Ask Boussola, the Opportunity radar, the schedule check and the Speak up form. The researcher tests it with real students.
- **Sunday morning:** the map, then polish and rehearse the demo at least twice.

---

## 8. Q10 answer prepared for the registration form (final version)

```
Boussola – the AI compass for student life at AUI

THE PROBLEM
AUI students receive dozens of emails every week about events, workshops, exchange sessions and deadlines. Most go unread, and the important ones get buried. This is a global pattern: in one university survey, 54% of students said they don't always read emails from their university, and research shows that email overload makes students miss time-sensitive information, especially students who already find the system hardest to navigate. On top of that, many students don't know which office handles their problem, where a professor's office is, or whom to email. Many are too shy to ask, and there is no simple way to report a problem or share an idea.

WHY IT MATTERS (TECH FOR INCLUSIVITY)
At university, knowing where to go and which opportunities exist often depends on who you know. Students with older siblings or well-connected friends hear about the exchange info session or the internship fair. First-generation students, students from small towns and public schools, international students and students with disabilities often miss them, and their voices are the least heard. Boussola makes this "insider knowledge" equally available to every student and gives everyone a voice.

OUR SOLUTION AND HOW IT WORKS
Boussola is a website with an AI assistant and five core features:
1. Ask Boussola: the student describes a problem in their own words (English, French or Darija). The assistant tells them which office to go to, shows it on the campus map, and gives the right contact with a ready-to-send email.
2. Opportunity radar: the student sets goals and interests (e.g. studying abroad, entrepreneurship, robotics). Boussola reads event announcements, keeps only those that match, and sorts them by deadline. A student planning an exchange is alerted to every OIP session and application deadline.
3. Schedule check: the student adds their class timetable, and Boussola warns them when an event conflicts with a class.
4. Speak up: students report a problem with dining services, an office, the library or any public space, and Boussola sends it to the right department, where the student can follow its status. They can also suggest events, trips, corrections and improvements, or point out a policy that doesn't make sense, and other students can upvote the best ideas. Reports can be anonymous to the office, and an AI filter keeps them respectful.
5. Safety button: if someone is sick or injured, one tap shows campus security's contact and what to do. It never replaces calling for help.
An interactive campus map shows buildings, offices and professors' offices. Accessible routes for students with reduced mobility come next.

PRIVACY BY DESIGN
The student's profile belongs to the student only: not AUI, not us. Reports can be sent anonymously. No health or mental-health details are stored. When a student says they are struggling, Boussola points them to the right support service without saving that information. One tap deletes everything.

TECHNOLOGIES
Python with Streamlit for the web app, a large language model API for the assistant and for reading announcements, a simple database for reports and suggestions, a campus directory we build ourselves (offices, locations, contacts), and an interactive map (Folium/Leaflet).

IMPACT
Fewer missed deadlines and opportunities, faster answers and less stress, especially for students who arrive without a network, plus a direct channel between students and the administration to fix problems and improve campus life. Boussola starts at AUI and can be adapted to any university in Morocco and worldwide, with universities as paying customers, because informed students stay, succeed and graduate.
```

---

## 9. Slide deck (Q11)

- **Link:** https://claude.ai/artifact/W6KCJaSmhjTMwGUCMvUE9W. It's private to Zouhair's account, so he has to share it for others to open it. It exports to PowerPoint or PDF via Share › Export.
- **Look:** navy `#0F2A3D`, warm off-white `#F6F3EC`, amber `#E9A23B`, burnt orange `#B5651D`. Headings in Rubik (it supports Arabic for بوصلة), body text in DM Sans. A compass drawing on the cover and closing slides.
- **10 slides, each with speaker notes:**
  1. **Cover:** "NEOCEDRUS HACKATHON 2026 · TECH FOR INCLUSIVITY", "Baousala", بوصلة, "The AI compass for student life at AUI", team names.
  2. **The problem, "Important information gets lost":** 54% of students don't always read university emails; nearly 3 in 4 say they get too many messages from their university; 41% feel uncomfortable asking questions in class.
  3. **Why it matters, "At university, opportunity often depends on who you know":** who misses out; research shows email overload hits the students who find the system hardest to navigate. "Boussola gives every student the same insider knowledge."
  4. **Our solution, "One place that knows AUI for you":** Ask Boussola, Opportunity radar, Schedule check, plus the campus map and a way to speak up.
  5. **How it works, "A student who wants to go abroad":** the 4-step exchange story above.
  6. **Speak up, "Report, suggest, stay safe":** report a problem, suggest anything, safety button. Anonymous to the office, with an AI respect filter.
  7. **Privacy by design, "The data belongs to the student. Not AUI. Not us.":** private by default (anonymous reports, one-tap delete); no sensitive data stored (Law 09-08); goals, not weaknesses; support, not surveillance.
  8. **The prototype, "How we build it":** a table of the 6 features and how each is built, plus "Built with: Python · Streamlit · LLM API · Database · Folium / Leaflet".
  9. **Impact and next steps, "From AUI to every university":** NOW, an AUI pilot (measure missed deadlines and time to find answers); NEXT, Outlook integration with IT approval, accessible routes, Darija and French; THEN, any university, Morocco first then worldwide. Universities pay because informed students stay and graduate.
  10. **Closing:** "Thank you · Boussola · No student left lost." with team names.

## 10. Sources for the pitch numbers
- Bowling Green State University survey on students not reading university emails (Inside Higher Ed): https://insidehighered.com/node/59020
- USC Pullias Center, 2026, on email overload and at-promise students: https://pass.pullias.usc.edu/?p=7039
- Study on students uncomfortable asking questions in class (41%; 93% of them would be more comfortable asking anonymously): https://arxiv.org/pdf/1901.01061
- Georgia Gwinnett College student survey, 2026 (nearly three-quarters receive too many communications)
- Law 09-08, sensitive data and CNDP authorization: https://upsilon-consulting.com/en/cndp-law-09-08-personal-data-protection-morocco/
- In the pitch, say these figures come from universities abroad, not AUI. That supports the point that every university has this problem.

## 11. Open items
- [ ] Decide on the spelling, "Baousala" or "Boussola", and make the slides and pitch match.
- [ ] Look up AUI security's real contact for the safety button.
- [ ] Ask neoCedrus about AI coding assistants and preparing data beforehand.
- [ ] Build the office directory spreadsheet, building GPS coordinates and sample emails.
- [ ] Install packages, do the Streamlit chat tutorial, get the Gemini key.
- [ ] Decide which 3 features are live in the demo (suggested: Ask Boussola, Opportunity radar, Speak up).
- [ ] Rehearse the pitch and the live demo.
