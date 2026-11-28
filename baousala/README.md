# Baousala · بوصلة

**The AI compass for student life at AUI.** neoCedrus Hackathon 2026 · Tech for Inclusivity.
Team: Zouhair Khaldoune, Rayan Khalis, Ait Si Hmid Ahmed.

Baousala helps every AUI student find the right office or professor, never miss an opportunity that matches
their goals, check events against their class schedule, report problems or suggest ideas respectfully,
and find campus security in one tap.

## Run it on your computer
1. Install Python (tick "Add Python to PATH") and Git.
2. Get the code:
   ```
   git clone <this repository's URL>
   cd <the folder>
   py -m pip install -r requirements.txt
   ```
3. Copy `.streamlit/secrets.example.toml` to `.streamlit/secrets.toml` and paste **your own** free Gemini key
   (https://aistudio.google.com → Get API key).
4. Start the app: `py -m streamlit run app.py`, then create your account (Sign up).

## Working together
- Read `docs/TEAM_SETUP.md`, then `AGENTS.md` (decisions, files, to-do list: Claude Code and Codex read it
  automatically) and `docs/PROGRESS.md` (what was done).
- Before you start: `git pull`. When you're done: `git add -A`, `git commit -m "what you did"`, `git push`.
- Never commit `.streamlit/secrets.toml`, `data/users.json` or `data/sessions.json` (already in `.gitignore`).

## Main files
`app.py` (start, login, menu) · `auth.py` (accounts) · `ui.py` (design) · `helpers.py` (data, AI, Microsoft) ·
`views/` (one file per page) · `data/` (offices, professors, buildings, safety, terms) · `tools/` (data import, https) · `docs/`.
