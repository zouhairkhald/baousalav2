# Team setup: work on Baousala together

The project folder is shared through OneDrive. Everyone works in the same folder, and every AI assistant
(Claude Code or Codex) reads `AGENTS.md`, the shared project memory, so it already knows everything we did.

## 1. Get the folder (once)
1. Open the OneDrive sharing email and click the link.
2. In OneDrive (browser) go to **Shared**, find `groupproject`, click **Add shortcut to My files**.
3. After a few minutes the folder appears in your computer's **OneDrive** folder.

## 2. Install the tools (once)
1. **Python** from python.org (tick "Add Python to PATH" during installation).
2. **VS Code** from code.visualstudio.com.
3. **Claude Code** or **Codex**, signed in with your own account.
4. Open the `groupproject` folder, right-click an empty space → **Open in Terminal**, then:
   ```
   py -m pip install -r requirements.txt
   ```

## 3. Start the app
```
py -m streamlit run app.py
```
It opens in the browser. Create your own account (Sign up). Stop the app with **Ctrl + C**.
Important: the project is in OneDrive, so the app does not notice code changes: stop it and start it again after editing.

## 4. Read what happened so far
- `docs/CONVERSATION.md`: the full conversation in which the app was built (if it has been exported there).
- `AGENTS.md`: the decisions, the files, and the to-do list.
- `docs/PROGRESS.md`: who did what, day by day.

## 5. Every work session
1. Tell the group what you work on (two people must not edit the same file at the same time:
   OneDrive would create "conflict" copies).
2. Open a terminal in `groupproject` and start your assistant: `claude` or `codex`.
3. Ask it: "Read AGENTS.md and docs/PROGRESS.md, then tell me what's left to do."
4. Work, test the app.
5. Before closing, say: **"Update docs/PROGRESS.md and AGENTS.md with what we did today."**

## Rules everyone follows (also in AGENTS.md)
- Never invent data (offices, rooms, contacts, coordinates): only official sources or what a teammate checked.
- Never share `.streamlit/secrets.toml` (API key) or `data/users.json` (accounts) outside the team.
- The chatbot answers only AUI questions, never writes ready-made emails, and replies in English, French or Arabic.
