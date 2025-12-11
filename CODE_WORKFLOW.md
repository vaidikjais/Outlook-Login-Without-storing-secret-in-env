# Code Workflow Documentation

Complete OAuth2 authentication flow with PKCE implementation for Microsoft/Outlook login.

## Complete Flow with Examples

### 1. User Visits Homepage (`/`)

**File:** `app/main.py` → Function: `home()`

```python
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Render home page - shows login button or user info based on auth state."""
    session_data = auth.get_session_from_request(request)
    return templates.TemplateResponse("index.html", {
        "request": request,
        "logged_in": session_data is not None,
        "user": session_data.get("user") if session_data else None,
    })
```

- Checks if user has a valid `session_id` cookie
- If logged in: Shows user name, email, and "Show my last emails" button
- If not logged in: Shows "Sign in with Microsoft" button

---

### 2. User Clicks "Sign in with Microsoft"

**File:** `app/templates/index.html`

```html
<a href="/auth/login">Sign in with Microsoft</a>
```

Browser sends request to `/auth/login` endpoint.

---

### 3. Generate PKCE Codes and Security Tokens

**File:** `app/main.py` → Function: `login()`
**Calls:** `app/auth.py` → Function: `get_authorization_url()`

```python
@app.get("/auth/login")
async def login():
    """Initiate OAuth2 login flow with Microsoft."""
    authorization_url, state = await auth.get_authorization_url()
    response = RedirectResponse(url=authorization_url)
    return response
```

**In `auth.py`:**

```python
async def get_authorization_url() -> tuple[str, str]:
    """Generate Microsoft OAuth2 authorization URL with PKCE."""
    # Generate random secret code (PKCE verifier)
    code_verifier = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode('utf-8').rstrip('=')
    # Result: "SomeRandomString123..."

    # Create scrambled version (PKCE challenge)
    code_challenge = base64.urlsafe_b64encode(
        hashlib.sha256(code_verifier.encode('utf-8')).digest()
    ).decode('utf-8').rstrip('=')
    # Result: "ScrambledHashString..."

    # Generate random state for CSRF protection
    state = secrets.token_urlsafe(32)
    # Result: "RandomStateToken123..."

    # Store verifier for later use (keyed by state)
    PKCE_STORE[state] = code_verifier
    # Structure: {"RandomStateToken123...": "SomeRandomString123..."}

    # Build Microsoft authorization URL
    params = {
        "client_id": "YOUR_APP_ID",
        "response_type": "code",
        "redirect_uri": "http://localhost:8000/auth/callback",
        "scope": "openid profile email Mail.Read User.Read",
        "state": "RandomStateToken123...",
        "code_challenge": "ScrambledHashString...",
        "code_challenge_method": "S256",  # SHA256
    }

    authorization_url = f"{MICROSOFT_AUTHORIZE_ENDPOINT}?{urlencode(params)}"
    # Result: "https://login.microsoftonline.com/common/oauth2/v2.0/authorize?client_id=...&state=...&code_challenge=..."

    return authorization_url, state
```

**What happens:**

- `code_verifier`: Secret we keep on server (like a password)
- `code_challenge`: Scrambled version we send to Microsoft
- `state`: Random token to prevent CSRF attacks
- Browser is redirected to Microsoft login page with these parameters

---

### 4. User Authenticates with Microsoft

**Microsoft's System (Not Our Code)**

User enters their Microsoft/Outlook email and password on Microsoft's login page.

Microsoft asks for permission and shows user what data the app will access (profile, emails, etc.).

User clicks "Accept" or "Yes".

---

### 5. Microsoft Redirects Back to Our App

**Browser is redirected to:**

```
http://localhost:8000/auth/callback?
  code=0.AAAhWdsHJ3gKQEiFGu9NXZ...&
  state=RandomStateToken123...
```

The `code` is a temporary authorization code (only valid for 10 minutes).

---

### 6. Exchange Authorization Code for Access Token

**File:** `app/main.py` → Function: `callback()`
**Calls:** `app/auth.py` → Function: `exchange_code_for_tokens()`

```python
@app.get("/auth/callback")
async def callback(request: Request, code: str = None, state: str = None, error: str = None):
    """Handle OAuth2 callback from Microsoft."""
    if error:
        return JSONResponse(status_code=400, content={"error": error})

    if not code or not state:
        raise HTTPException(status_code=400, detail="Missing code or state parameter")

    try:
        # Exchange the code for tokens
        token_response = await auth.exchange_code_for_tokens(code, state)
        access_token = token_response.get("access_token")
        refresh_token = token_response.get("refresh_token")
```

**In `auth.py`:**

```python
async def exchange_code_for_tokens(code: str, state: str) -> Dict:
    """Exchange authorization code for access and refresh tokens using PKCE."""
    # Retrieve the stored code_verifier using the state
    code_verifier = PKCE_STORE.pop(state, None)
    # Result: "SomeRandomString123..."

    if not code_verifier:
        raise HTTPException(status_code=400, detail="Session expired. Please log in again.")

    # Build token request
    token_data = {
        "client_id": "YOUR_APP_ID",
        "grant_type": "authorization_code",
        "code": "0.AAAhWdsHJ3gKQEiFGu9NXZ...",  # Code from Microsoft
        "redirect_uri": "http://localhost:8000/auth/callback",
        "code_verifier": "SomeRandomString123...",  # Our secret code
    }

    # Send to Microsoft's token endpoint
    response = await client.post(
        "https://login.microsoftonline.com/common/oauth2/v2.0/token",
        data=token_data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    # Microsoft verifies the code_challenge matches our code_verifier
    # If valid, Microsoft responds with tokens

    return response.json()
    # Result: {
    #     "token_type": "Bearer",
    #     "expires_in": 3599,
    #     "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiIs...",
    #     "refresh_token": "M.R3_BAY...",
    #     "id_token": "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9..."
    # }
```

**Back in `main.py` → `callback()`:**

```python
        # Get user information using the access token
        user_info = await auth.get_user_info(access_token)
        # Result: {"id": "12345", "name": "Vaidik Jaiswal", "email": "vaidik@example.com"}

        # Create a session
        session_id = auth.create_session(
            access_token=access_token,
            refresh_token=refresh_token,
            user_info=user_info
        )
        # Result: "550e8400-e29b-41d4-a716-446655440000"

        # Redirect to home with session cookie
        response = RedirectResponse(url="/", status_code=302)
        response.set_cookie(
            key="session_id",
            value="550e8400-e29b-41d4-a716-446655440000",
            httponly=True,  # JavaScript can't access
            max_age=3600 * 24,  # Valid for 24 hours
            samesite="lax"  # CSRF protection
        )
        return response
```

**What happens:**

- Server stores the access token in memory with session ID
- Browser receives a cookie with the session ID
- Browser is redirected back to home page (`/`)

---

### 7. User is Now Logged In

**File:** `app/main.py` → Function: `home()`

When user visits `/`:

```python
session_data = auth.get_session_from_request(request)
# Browser sends session_id cookie
# We look up session_data using that ID
# Result: {
#     "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiIs...",
#     "refresh_token": "M.R3_BAY...",
#     "user": {"id": "12345", "name": "Vaidik Jaiswal", "email": "vaidik@example.com"}
# }
```

Page shows:

- User's name and email
- "Show my last emails" button
- "Logout" button

---

### 8. Fetching User Profile

**File:** `app/main.py` → Endpoint: `GET /me`

```python
@app.get("/me")
async def get_current_user(request: Request):
    """Get current user information (requires authentication)."""
    session_data = auth.get_session_from_request(request)
    if not session_data:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return JSONResponse(content=session_data.get("user"))
```

Frontend calls this and displays user info.

---

### 9. Fetching Emails from Microsoft Graph

**File:** `app/main.py` → Endpoint: `GET /emails`
**Calls:** `app/services.py` → Function: `fetch_user_emails()`

```python
@app.get("/emails")
async def get_emails(request: Request):
    """Fetch user's latest emails from Microsoft Graph."""
    session_data = auth.get_session_from_request(request)
    if not session_data:
        raise HTTPException(status_code=401, detail="Not authenticated")

    access_token = session_data.get("access_token")
    if not access_token:
        raise HTTPException(status_code=401, detail="No access token")

    emails = await services.fetch_user_emails(access_token, top=20)
    return JSONResponse(content={"emails": emails})
```

**In `services.py`:**

```python
async def fetch_user_emails(access_token: str, top: int = 5) -> List[Dict]:
    """Fetch user's recent emails from Microsoft Graph."""
    params = {
        "$top": 20,  # Fetch 20 emails
        "$select": "subject,from,receivedDateTime,hasAttachments,isRead",  # Only these fields
        "$orderby": "receivedDateTime desc",  # Newest first
    }

    # Use the access token to call Microsoft Graph
    response = await client.get(
        "https://graph.microsoft.com/v1.0/me/messages",
        params=params,
        headers={"Authorization": f"Bearer {access_token}"},
        # "Bearer {token}" means "I have permission from this user"
    )

    # Microsoft responds with emails
    data = response.json()
    # Result: {
    #     "value": [
    #         {
    #             "subject": "Meeting Tomorrow",
    #             "from": {"emailAddress": {"name": "John", "address": "john@example.com"}},
    #             "receivedDateTime": "2025-12-11T10:30:00Z",
    #             "hasAttachments": false,
    #             "isRead": true
    #         },
    #         ...more emails...
    #     ]
    # }

    # Filter and format emails
    emails = []
    for message in data.get("value", []):
        from_data = message.get("from", {})
        email_address = from_data.get("emailAddress", {})
        sender_name = email_address.get("name", "").strip()
        sender_email = email_address.get("address", "").strip()
        subject = message.get("subject", "").strip()

        # Skip corrupted emails (missing sender or subject)
        if not sender_email or not subject:
            continue

        email_info = {
            "subject": subject,
            "from": {"name": sender_name, "email": sender_email},
            "receivedDateTime": message.get("receivedDateTime"),
            "hasAttachments": message.get("hasAttachments", False),
            "isRead": message.get("isRead", False),
        }
        emails.append(email_info)

    return emails
```

**Frontend receives:**

```json
{
  "emails": [
    {
      "subject": "Meeting Tomorrow",
      "from": {"name": "John Doe", "email": "john@example.com"},
      "receivedDateTime": "2025-12-11T10:30:00Z",
      "hasAttachments": false,
      "isRead": true
    },
    ...more emails...
  ]
}
```

---

### 10. User Logs Out

**File:** `app/main.py` → Function: `logout()`

```python
@app.get("/auth/logout")
async def logout(request: Request):
    """Log out the current user and clear session."""
    session_id = request.cookies.get("session_id")
    if session_id:
        auth.delete_session(session_id)  # Remove from SESSIONS dict

    response = RedirectResponse(url="/", status_code=302)
    response.delete_cookie("session_id")  # Remove browser cookie
    return response
```

**What happens:**

- Session is deleted from server memory
- Browser cookie is cleared
- User is redirected to home page
- Home page shows "Sign in with Microsoft" button again

---

## Data Structure Reference

### SESSIONS Dictionary (In-Memory)

```python
SESSIONS = {
    "550e8400-e29b-41d4-a716-446655440000": {
        "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiIs...",
        "refresh_token": "M.R3_BAY...",
        "user": {
            "id": "12345",
            "name": "Vaidik Jaiswal",
            "email": "vaidik@example.com"
        }
    }
}
```

### PKCE_STORE Dictionary (In-Memory)

```python
PKCE_STORE = {
    "RandomStateToken123...": "SomeRandomString123..."
}
```

---

## Security Guarantees

1. **PKCE Protection**: Even if someone intercepts the authorization code, they can't exchange it without the original `code_verifier`
2. **State Protection**: The `state` parameter prevents CSRF attacks by ensuring the callback came from the same user
3. **HttpOnly Cookies**: JavaScript can't access `session_id`, preventing XSS attacks
4. **SameSite Policy**: Prevents cookies from being sent on cross-site requests
5. **No Password Storage**: We never see the user's Microsoft password
6. **Token Expiration**: Access tokens expire after ~1 hour, limiting damage if leaked

---

## Testing the Flow Manually

```bash
# 1. Start the app
fastapi dev app/main.py

# 2. Visit in browser
open http://localhost:8000

# 3. Click "Sign in with Microsoft"
# (You'll be taken to Microsoft login)

# 4. Enter credentials and accept permissions
# (You'll be redirected back)

# 5. See your profile and emails
# (Session is active)

# 6. Click "Logout"
# (Session is deleted)

# 7. Verify "Sign in with Microsoft" button appears again
```
