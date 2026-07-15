# Google Integration Setup

## Prerequisites

1. A Google Cloud Project
2. Gmail API enabled
3. Google Calendar API enabled
4. OAuth 2.0 credentials configured

## Step 1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable the Gmail API
4. Enable the Google Calendar API

## Step 2: Configure OAuth Consent

1. Go to "APIs & Services" → "OAuth consent screen"
2. Choose "External" user type
3. Fill required fields (app name, support email)
4. Add scopes:
   - `https://www.googleapis.com/auth/gmail.readonly`
   - `https://www.googleapis.com/auth/gmail.send`
   - `https://www.googleapis.com/auth/gmail.modify`
   - `https://www.googleapis.com/auth/calendar.readonly`
   - `https://www.googleapis.com/auth/calendar.events`
5. Add test users (your email address)

## Step 3: Create Credentials

1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "OAuth client ID"
3. Application type: "Desktop app"
4. Download the JSON file

## Step 4: Configure JARVIS

### Option A: Environment Variables

Add to `.env`:
```env
GOOGLE_CLIENT_ID=your_client_id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your_client_secret
GOOGLE_REDIRECT_URI=http://localhost:8080
```

### Option B: Credentials File

Place the downloaded JSON at `~/.config/jarvis/credentials.json`

> **Note:** Google OAuth is only needed for Gmail and Calendar integration.
> The AI brain uses Groq (LLaMA/Mixtral) which requires a separate `GROQ_API_KEY`.

## Step 5: Authenticate

1. Run JARVIS
2. Type `/auth google`
3. A browser window will open for Google login
4. Approve the requested permissions
5. Token saved to `~/.config/jarvis/google_token.json`

## Token Management

- Tokens stored at `~/.config/jarvis/google_token.json`
- Auto-refreshed when expired
- To re-authenticate: delete the token file or run `/auth google` again

## Troubleshooting

### "Access blocked" error
- Ensure the OAuth consent screen is in "Testing" mode
- Add your email as a test user

### "Token refresh failed"
- Delete `~/.config/jarvis/google_token.json`
- Run `/auth google` again

### "API not enabled"
- Enable Gmail API and Calendar API in Google Cloud Console
