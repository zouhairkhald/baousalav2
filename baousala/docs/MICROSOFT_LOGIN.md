# Set up "Sign in with Microsoft" (for the Opportunity radar)

Baousala never sees a password. The student clicks **Sign in with Microsoft**, signs in on Microsoft's own page,
and Microsoft gives Baousala permission to **read** that student's emails (Mail.Read) for this session only.
To make this work, Baousala must be registered once in Microsoft's Azure portal (free). ~10 minutes.

## 1. Register the app
1. Go to https://portal.azure.com and sign in (your AUI account, or a personal Microsoft account).
2. Search **"App registrations"** → **New registration**.
3. **Name:** `Baousala`
4. **Supported account types:**
   - Signed in with your **AUI account** → choose *Accounts in this organizational directory only (Single tenant)*.
   - Signed in with a **personal account** → choose *Accounts in any organizational directory (Multitenant)*.
5. **Redirect URI:** platform **Web**, address `http://localhost:8501/oauth2callback`
6. Click **Register**.

## 2. Copy the IDs
On the app's **Overview** page, copy:
- **Application (client) ID**

## 3. Create a secret
1. **Certificates & secrets** → **Client secrets** → **New client secret** → description `baousala`, expiry 6 months → **Add**.
2. Copy the **Value** right away (it is shown only once). Not the "Secret ID".

## 4. Give the permissions
1. **API permissions** → **Add a permission** → **Microsoft Graph** → **Delegated permissions**.
2. Tick: `openid`, `profile`, `email`, `offline_access`, `User.Read`, `Mail.Read` → **Add permissions**.

## 5. Paste into the app
Open `.streamlit/secrets.toml` and replace the two `PASTE-...` values in the `[auth.microsoft]` part:
```toml
client_id = "the Application (client) ID"
client_secret = "the secret Value"
```
Save, then restart the app (Ctrl+C, then `py -m streamlit run app.py`).

## If Microsoft says "Need admin approval"
AUI's IT controls which apps can read students' emails. Then IT must approve the app. Short message for them:

> Hello, we are AUI students building "Baousala" (neoCedrus Hackathon 2026), a student assistant that shows each
> student the announcement emails matching their goals. It uses Microsoft sign-in with the delegated permission
> Mail.Read (read-only, only the signed-in student's own mailbox, nothing stored). Could you approve the app
> "Baousala" (client ID: ...) for AUI accounts? Thank you.

## Privacy reminder (shown to the student before scanning)
The last 14 days of emails (max 50) are sent to Google Gemini's free tier to find the ones matching the student's
goals. Google may use free-tier requests to improve its products. Nothing is saved by Baousala. For a real launch,
use a paid plan with data protection.
