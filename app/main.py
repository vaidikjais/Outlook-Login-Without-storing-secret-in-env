"""
Main FastAPI application for Microsoft OAuth2 demo.
Handles authentication flow and serves the web interface.
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.config import settings
from app import auth
from app import services


# Initialize FastAPI app
app = FastAPI(
    title="Microsoft OAuth2 Demo",
    description="A demo application showing Microsoft/Outlook login with OAuth2",
    version="1.0.0"
)

# Mount static files (CSS, JavaScript)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Setup Jinja2 templates
templates = Jinja2Templates(directory="app/templates")


@app.on_event("startup")
async def startup_event():
    """Validate configuration on startup."""
    try:
        settings.validate()
    except ValueError as e:
        print(f"Configuration error: {e}")
        raise


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Render home page - shows login button or user info based on auth state."""
    session_data = auth.get_session_from_request(request)
    
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "logged_in": session_data is not None,
            "user": session_data.get("user") if session_data else None,
        }
    )


@app.get("/auth/login")
async def login():
    """Initiate OAuth2 login flow with Microsoft."""
    authorization_url, state = await auth.get_authorization_url()
    response = RedirectResponse(url=authorization_url)
    return response


@app.get("/auth/callback")
async def callback(request: Request, code: str = None, state: str = None, error: str = None):
    """Handle OAuth2 callback from Microsoft."""
    if error:
        return JSONResponse(
            status_code=400,
            content={"error": f"Authorization failed: {error}"}
        )
    
    if not code or not state:
        raise HTTPException(status_code=400, detail="Missing code or state parameter")
    
    try:
        token_response = await auth.exchange_code_for_tokens(code, state)
        access_token = token_response.get("access_token")
        refresh_token = token_response.get("refresh_token")
        
        if not access_token:
            raise HTTPException(status_code=400, detail="No access token received")
        
        user_info = await auth.get_user_info(access_token)
        
        session_id = auth.create_session(
            access_token=access_token,
            refresh_token=refresh_token,
            user_info=user_info
        )
        
        response = RedirectResponse(url="/", status_code=302)
        response.set_cookie(
            key="session_id",
            value=session_id,
            httponly=True,
            max_age=3600 * 24,
            samesite="lax"
        )
        response.delete_cookie("oauth_state")
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail="Authentication failed")


@app.get("/auth/logout")
async def logout(request: Request):
    """Log out the current user and clear session."""
    session_id = request.cookies.get("session_id")
    if session_id:
        auth.delete_session(session_id)
    
    response = RedirectResponse(url="/", status_code=302)
    response.delete_cookie("session_id")
    return response


@app.get("/me")
async def get_current_user(request: Request):
    """Get current user information (requires authentication)."""
    session_data = auth.get_session_from_request(request)
    
    if not session_data:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    return JSONResponse(content=session_data.get("user"))


@app.get("/emails")
async def get_emails(request: Request):
    """Fetch user's latest emails from Microsoft Graph."""
    session_data = auth.get_session_from_request(request)
    
    if not session_data:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    access_token = session_data.get("access_token")
    if not access_token:
        raise HTTPException(status_code=401, detail="No access token")
    
    try:
        emails = await services.fetch_user_emails(access_token, top=20)
        return JSONResponse(content={"emails": emails})
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to fetch emails")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "Microsoft OAuth2 Demo"}


# Run with: uvicorn app.main:app --reload
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
