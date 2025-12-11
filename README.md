# Microsoft OAuth2 Demo App

A simple FastAPI application demonstrating OAuth2 authentication with Microsoft/Outlook using PKCE (Proof Key for Code Exchange).

## Features

- ✅ OAuth2 Authorization Code Flow with PKCE
- ✅ Microsoft/Outlook login integration
- ✅ User profile retrieval (name, email)
- ✅ Email fetching from Microsoft Graph
- ✅ Session management with secure HttpOnly cookies
- ✅ Clean, responsive UI

## Tech Stack

- **Backend:** FastAPI 0.104.1
- **Server:** Uvicorn
- **HTTP Client:** httpx (async)
- **Templates:** Jinja2
- **Frontend:** Plain HTML5, vanilla JavaScript, CSS3
- **Package Manager:** uv

## Prerequisites

- Python 3.12+
- Microsoft Azure App Registration (Client ID and Secret)
- `.env` file with required environment variables

## Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd authWithurl
```

### 2. Create Python Virtual Environment

```bash
uv venv
source .venv/bin/activate  # On macOS/Linux
# or
.venv\Scripts\activate  # On Windows
```

### 3. Install Dependencies

```bash
uv pip install -r requirements.txt
# or
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
MICROSOFT_CLIENT_ID=your_client_id_here
MICROSOFT_CLIENT_SECRET=your_client_secret_here
MICROSOFT_TENANT=common
MICROSOFT_REDIRECT_URI=http://localhost:8000/auth/callback
```

To get these credentials:

1. Go to [Azure Portal](https://portal.azure.com)
2. Create a new App Registration
3. Copy the Client ID
4. Create a Client Secret
5. Add Redirect URI: `http://localhost:8000/auth/callback`
6. Grant permissions: `User.Read`, `Mail.Read`

### 5. Run the Application

```bash
fastapi dev app/main.py
```

The app will be available at `http://localhost:8000`

## Project Structure

```
authWithurl/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application and routes
│   ├── config.py            # Configuration and settings
│   ├── auth.py              # OAuth2 and session management
│   ├── services.py          # Microsoft Graph API calls
│   ├── templates/
│   │   └── index.html       # Main UI template
│   └── static/
│       ├── script.js        # Frontend logic
│       └── styles.css       # Styling
├── main.py                  # Entry point
├── .env                     # Environment variables (gitignored)
├── .env.example             # Example environment file
├── pyproject.toml           # Project metadata
├── requirements.txt         # Python dependencies
├── CODE_WORKFLOW.md         # Detailed code flow documentation
└── README.md                # This file
```

## How It Works

### Authentication Flow

1. User clicks "Sign in with Microsoft"
2. App generates PKCE codes (`code_verifier`, `code_challenge`)
3. User is redirected to Microsoft login page
4. User authenticates and grants permissions
5. Microsoft redirects back with authorization code
6. App exchanges code for access token using PKCE
7. App fetches user info and creates session
8. User is logged in with secure session cookie

### Key Endpoints

- `GET /` - Home page (shows login button or user info)
- `GET /auth/login` - Initiate OAuth2 flow
- `GET /auth/callback` - OAuth2 callback endpoint
- `GET /auth/logout` - Clear session and log out
- `GET /me` - Get current user info (JSON)
- `GET /emails` - Get user's emails from Microsoft Graph (JSON)
- `GET /health` - Health check endpoint

## Security Features

- ✅ PKCE (Proof Key for Code Exchange) for secure token exchange
- ✅ HttpOnly cookies to prevent XSS attacks
- ✅ SameSite cookie policy for CSRF protection
- ✅ State parameter validation for CSRF protection
- ✅ Secure session management
- ✅ Never stores user passwords

## Development

### Running Tests

```bash
pytest
```

### Code Formatting

```bash
black app/
isort app/
```

### Type Checking

```bash
mypy app/
```

## Deployment

For production deployment:

1. Set `MICROSOFT_REDIRECT_URI` to your production domain
2. Use HTTPS (required by OAuth2)
3. Replace in-memory session store with Redis or database
4. Set secure environment variables
5. Use a production ASGI server (Gunicorn, etc.)

Example with Gunicorn:

```bash
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app
```

## Troubleshooting

### "AADSTS90023: Public clients can't send a client secret"

This is expected behavior. The app uses PKCE which doesn't require sending the client secret to the token endpoint.

### "State parameter not found"

Ensure cookies are being sent between requests. Check that SameSite is set appropriately.

### Emails not showing up

If you see corrupted emails being filtered:

- The app skips emails missing sender email or subject
- Try clicking "Show my last emails" again
- Your mailbox may have legacy test data

## Resources

- [OAuth2 Documentation](https://tools.ietf.org/html/draft-ietf-oauth-v2-1)
- [PKCE RFC 7636](https://tools.ietf.org/html/rfc7636)
- [Microsoft Graph API](https://graph.microsoft.com)
- [FastAPI Documentation](https://fastapi.tiangolo.com)

## License

MIT License - feel free to use this for learning and projects.

## Contributing

Pull requests are welcome. For major changes, please open an issue first.

---

**Note:** This is a demo application. For production use, implement token refresh, persistent session storage, rate limiting, and proper error handling.
