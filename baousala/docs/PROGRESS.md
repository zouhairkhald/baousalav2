# Progress log

Newest at the bottom. One or two lines per work session: date, who, what changed, what's next.

- 2026-11-26: Installed Python packages and VS Code. Built the whole Streamlit app (6 features).
  Filled `data/offices.csv` from the AUI catalog, the 2026-2027 Student Handbook, official Outlook emails and the team's
  answers; wrote `data/safety.md`. Connected Gemini (`gemini-3.5-flash`) and tested Ask Baousala live. Added 199 professors.
- 2026-11-27: Added `AGENTS.md` (shared memory, read by Codex; `CLAUDE.md` imports it for Claude Code) and this log
  so the team can work from several computers with either tool.
  Next: GPS coordinates, code walkthrough, user testing.
- 2026-11-27: Fixed the slow chatbot (thinking off, streaming, faster model `gemini-3.1-flash-lite` + automatic backup):
  answers now in about 1.5-3 s instead of 30+ s. Redesigned the whole app in AUI's official style (top menu, banners,
  cards, Lora/Public Sans fonts, emergency strip, call buttons on Safety, example questions in the chat).
- 2026-11-27: Chatbot: removed the police number, restricted it to AUI questions, removed ready-made email drafts,
  replaced Darija with Arabic (Darija questions get Modern Standard Arabic replies), right-to-left display for Arabic.
- 2026-11-27: Campus map: added 10 GPS locations from Google Maps (Buildings 1, 4, 8B, 9, 10, 14, 26, 38, 39 and the
  Library), only places whose Google name matches exactly. Missing: Buildings 2, 3, 6, 7, 33.
- 2026-11-27: Map: added Buildings 11, 17, 27, 59, Main Gate, Student Center, Fitness Center, Downtown Residence from
  Google Maps (18 locations total). 58 and 63 are not on Google Maps; 56 and 24 left out (Google pins look wrong).
- 2026-11-27: Map rebuilt as a campus directory: imported 189 professors from aui.ma (offices, hours, extensions,
  emails) with `tools/import_faculty.py`; search, categories, building cards, Walk there, missing list, pin tool
  (`docs/PIN_TOOL.md`). Next: pin Buildings 16, 7, 6, 8, 5 on campus.
- 2026-11-27: Radar: "Sign in with Microsoft" + automatic inbox reading (14 days, max 50), shows only emails matching
  the student's goals, consent box before sending emails to Gemini. Waiting for the Azure app registration.
- 2026-11-27: Added sign up / log in before the app (name, student ID, @aui.ma email, password, terms checkbox),
  Remember me (30 days, tested in a real browser), Log out and Delete my account in the footer. Terms in data/terms.md.
  Tried to register the Microsoft app: AUI blocks app registration for students (error 401) -> needs AUI IT.
- 2026-11-27: Sent the setup email to Zouhair (Z.Khaldoune@aui.ma) from Rayan's Outlook. Folder share via OneDrive:
  to be done by Rayan from File Explorer (personal OneDrive Rayan.2023@outlook.fr).
- 2026-11-27: Project uploaded to a private GitHub repository (rayan108228/baousala); Ahmed (SiHmiDcode) and Zouhair
  (zouhairkhald) invited with write access. Added README.md and .streamlit/secrets.example.toml.
