# Baousala: shared project memory (read this first)

Team project for the neoCedrus Hackathon 2026 at AUI (theme: Tech for Inclusivity), Fri 27 to Sun 29 Nov 2026.
Team: Zouhair Khaldoune, Rayan Khalis, Ait Si Hmid Ahmed. All three are beginner programmers (CSC1401 Python).
The full brief (idea, features, pitch, slides) is in `docs/brief.md`. The name is **Baousala** (decided).
Code on GitHub (private): https://github.com/rayan108228/baousala (collaborators: SiHmiDcode, zouhairkhald).
**Before working: `git pull`. After: `git add -A`, `git commit -m "..."`, `git push`.** Secrets/accounts are not on GitHub:
each teammate copies `.streamlit/secrets.example.toml` to `.streamlit/secrets.toml` with their own Gemini key.
New teammate? Start with `README.md` and `docs/TEAM_SETUP.md`. The full build conversation may be in `docs/CONVERSATION.md`.

This file is shared by the whole team. Every teammate's AI assistant reads it (Claude Code through `CLAUDE.md`,
Codex directly), so keep it up to date:
**at the end of each work session, add a dated line to `docs/PROGRESS.md`** (say who and which tool) and update the
sections below if anything changed. Edit this file (`AGENTS.md`), never `CLAUDE.md`, which only imports it.

## How the team wants the AI assistant (Claude or Codex) to work
- Explain simply and step by step; the team wants to understand the code.
- **Never invent data.** Office locations, contacts, coordinates, etc. come only from the team or from official
  sources (AUI catalog, Student Handbook, official AUI emails). If something is missing, leave it empty and ask.
- If an instruction is unclear, ask for clarification before doing anything.
- Use only sample or fake student data with the AI (the free Gemini tier may use requests to improve Google's products).
  EXCEPTION decided by the team (27 Nov 2026): the Opportunity radar sends the signed-in student's full emails to Gemini,
  only after the student ticks a consent box that explains this.
- Check library versions and Gemini model IDs before using them.

## The app
- Python + Streamlit web app. Run it from this folder: `py -m streamlit run app.py` (on Windows use `py`, not `python`).
- AI: Gemini via `google-genai`. Key and model go in `.streamlit/secrets.toml` (**private, never shared or committed**;
  each teammate creates their own free key at https://aistudio.google.com). Main model: `gemini-3.1-flash-lite`
  (1-3 s answers, tested 27 Nov 2026); backup `GEMINI_BACKUP_MODEL = "gemini-3.5-flash"` is used automatically if the
  main one is busy. `gemini-3.5-flash` alone was often 30+ s or timed out; `gemini-2.5-flash` is closed to new users.
- Speed settings in `helpers.py` (keep them): thinking turned off (`thinking_budget=0`, this was the main cause of
  the slow chatbot: 33 s → 2 s), one cached client, 15 s timeout, tries main → main → backup, streaming answers in
  Ask Baousala, and professors are only sent to the AI when the question is about a professor.
- Packages: `py -m pip install -r requirements.txt` (streamlit 1.67.0, google-genai 3.6.1, folium 1.0.0, streamlit-folium 0.28.0,
  streamlit-js-eval 1.0.0 for the phone-location pin tool, Authlib 1.9.10 for Microsoft sign-in).
- The project is in OneDrive: Streamlit does NOT notice file changes there. After editing code, stop the app (Ctrl+C) and start it again.

### Files
- `app.py`: emergency strip, login gate (`auth.require_login()`), top menu bar, logo, footer (signed-in name, Log out,
  Delete my account, Delete all my data).
- `auth.py`: sign up / log in / Remember me (30 days) / terms agreement. Accounts in `data/users.json` (passwords hashed
  with PBKDF2 + salt, never stored readable), remember-me codes in `data/sessions.json` (only their hashes). Both files
  are private (gitignored). Terms text: `data/terms.md`.
- `ui.py`: the design pieces (banners, stat row, cards, steps, privacy box) and all the CSS.
- `assets/`: `logo.svg` and `icon.svg` (compass logo). `.streamlit/config.toml`: theme colors and fonts.
- `helpers.py`: reading data files, the `ask_ai()` function, time helpers (`time_to_minutes`, `times_overlap`), the map.
- `views/`: one file per page: `home.py`, `ask.py` (Ask Baousala), `radar.py` (Opportunity radar), `schedule.py`
  (Schedule check), `speak_up.py` (reports, suggestions, upvotes, status, office view demo), `safety.py`, `campus_map.py`.
- `tools/import_faculty.py`: refreshes professors from AUI's official faculty pages (aui.ma). `tools/make_https_cert.py`
  + `docs/PIN_TOOL.md`: run the app in https so a phone can pin buildings with its GPS.
- `data/`: `offices.csv` (263 rows), `safety.md`, `buildings.csv` (18 locations), `reports.csv` (created by Speak up; not shared).
  `data/README.md` explains every column and the sources.

### Decisions already made
- Login (27 Nov 2026): sign up with full name, student ID (digits), AUI email (@aui.ma only), password (8+), and a required
  terms checkbox; log in with email or student ID; "Remember me" stores a random code in the browser (localStorage).
  No password reset by email yet.
- Ask Baousala only answers AUI / student-life questions and politely refuses anything else (27 Nov 2026).
  It answers only from `offices.csv`; the team decided NOT to add the catalog/handbook rules as a knowledge base.
- Ask Baousala NEVER writes ready-to-copy emails, drafts or templates: it only explains the solution (which office,
  where, how to contact it, what to do). Languages: English, French, Arabic (Modern Standard). Darija questions get
  Arabic replies; never reply in Darija. These two rules replace what `docs/brief.md` says (27 Nov 2026).
- Design (27 Nov 2026): AUI's official colors from aui.ma (indigo #201747, green #1A5632, gold #F7C668, slate #425B76),
  white pages, serif titles inspired by Harvard/Stanford, top menu bar. Fonts: Lora (titles), Public Sans (text),
  Noto Naskh Arabic (loaded in ui.py). Font names must not contain numbers (Streamlit doesn't quote them) and each
  theme font setting may load only one web font.
- All 6 features have working code. Privacy: goals, timetable and chats stay in the browser tab only (never saved to disk).
- Speak up: an AI respect filter checks every message; if the AI can't check it, the message is not sent.
  Anonymous reports never store the name. Categories come from the brief.
- Schedule check: if an event has no end time, it is counted as 1 hour (shown on screen).
- Restaurants keep their official AUI names (La cantine Gourmet, American G&B, El Piccolo in Building 3; L'instant in Building 2;
  Clubhouse in Building 14). Business Office has no email. Campus Store, Dining Services Office and UHP have no building on purpose.
- Professors (27 Nov 2026): 189 from AUI's official faculty pages (aui.ma, 172 with building + room, office hours,
  extension, email), plus 40 kept from the catalog/Outlook who are not on aui.ma. Re-run `py tools/import_faculty.py` to refresh.
- Opportunity radar (27 Nov 2026): "Sign in with Microsoft" (st.login, OIDC, AUI tenant) with read-only Mail.Read;
  reads the last 14 days (max 50) of the inbox via Microsoft Graph (`helpers.fetch_inbox`), AI reads 8 emails per call,
  shows ONLY emails matching the goals (+ "Open in Outlook"). Student ID is read from the AUI display name "< 123456 >".
  Paste mode stays as plan B. Setup: `docs/MICROSOFT_LOGIN.md` (client_id/secret go in `[auth.microsoft]` in secrets.toml).
- Campus map (27 Nov 2026): search anything, category filters/colors, building cards (offices + professors inside),
  "Walk there" (Google Maps directions), "Not on the map yet" list, team pin tool (GPS or pasted coordinates).
  Base map: OpenStreetMap (CartoDB now needs a key) + Esri satellite layer. Pin icons use Font Awesome (prefix="fa").

## Still to do (keep this list current)
- [ ] Register Baousala in the Azure portal (docs/MICROSOFT_LOGIN.md) and paste client_id + client_secret; AUI IT may
      need to approve Mail.Read. Then test sign-in with a team member's account.
- [ ] GPS coordinates still missing (use the pin tool, see docs/PIN_TOOL.md): Buildings 16 (25 professors), 7 (21), 6 (17),
      8 (16), 5 (10), 2, 3, 33, 58, 63, plus 56 and 24 (Google pins look wrong). 18 locations were added
      from Google Maps on 27 Nov 2026 (see `data/README.md`); check all pins on campus when possible.
      (Columns `building,latitude,longitude`; names must match `offices.csv` exactly, e.g. "Building 8B".)
- [ ] Professors' offices: 17 aui.ma profiles have no office listed; only add what a teammate or an official source gives.
- [ ] Code walkthrough for the team, file by file (starting with `app.py`).
- [ ] Test every feature with real users on Saturday; rehearse the demo and pitch.
