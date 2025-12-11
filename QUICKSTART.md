# Quick Start Guide

Get the app running in 5 minutes.

## 1. Prerequisites

- Python 3.12+
- Microsoft/Outlook account
- Azure App Registration (see step 2)

## 2. Set Up Azure App Registration

1. Go to [Azure Portal](https://portal.azure.com)
2. Click "App registrations" → "New registration"
3. Name: `OAuth2_Demo_App`
4. Leave other settings as default → "Register"
5. Copy the **Application (client) ID**
6. Go to "Certificates & secrets" → "New client secret"
7. Create a secret and copy its **Value**
8. Go to "Authentication" → "Add a platform" → "Web"
9. Redirect URI: `http://localhost:8000/auth/callback`
10. Check "ID tokens" under "Implicit grant and hybrid flows"
11. Go to "API permissions" → "Add a permission"
12. Select "Microsoft Graph" → "Delegated permissions"
13. Search and add: `User.Read`, `Mail.Read`
14. Click "Grant admin consent"

## 3. Clone & Setup

```bash
git clone <repository-url>
cd authWithurl
```

## 4. Create Virtual Environment

```bash
uv venv
source .venv/bin/activate  # macOS/Linux
# or
.venv\Scripts\activate  # Windows
```

## 5. Install Dependencies

```bash
uv pip install -r requirements.txt
```

## 6. Configure Environment

Create `.env` file:

```env
MICROSOFT_CLIENT_ID=paste_your_client_id_here
MICROSOFT_CLIENT_SECRET=paste_your_client_secret_here
MICROSOFT_TENANT=common
MICROSOFT_REDIRECT_URI=http://localhost:8000/auth/callback
```

## 7. Run the App

```bash
fastapi dev app/main.py
```

Output:

```
INFO:     Uvicorn running on http://127.0.0.1:8000
```

## 8. Test It

1. Open `http://localhost:8000` in browser
2. Click "Sign in with Microsoft"
3. Log in with your Microsoft/Outlook account
4. Accept permissions
5. See your profile and emails!

## Troubleshooting

| Issue                                       | Solution                                             |
| ------------------------------------------- | ---------------------------------------------------- |
| "Missing MICROSOFT_CLIENT_ID"               | Create `.env` file with correct values from step 2   |
| "AADSTS90023: Public client"                | This is normal - PKCE handles it automatically       |
| Browser says "localhost refused to connect" | Make sure FastAPI is running (step 7)                |
| Can't log in                                | Check if redirect URI exactly matches Azure settings |

## Next Steps

- Read [README.md](README.md) for full documentation
- Check [CODE_WORKFLOW.md](CODE_WORKFLOW.md) to understand how it works
- See [CONTRIBUTING.md](CONTRIBUTING.md) if you want to contribute

---

Need help? Check the troubleshooting section in README.md or open an issue.
