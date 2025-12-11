"""
Authentication module for Microsoft OAuth2 flow using PKCE.
Handles login, callback, and session management.
"""

import secrets
import uuid
import hashlib
import base64
from typing import Dict, Optional
from urllib.parse import urlencode

import httpx
from fastapi import HTTPException, Request, Response
from fastapi.responses import RedirectResponse

from app.config import settings


# Simple in-memory session store
# In production, use Redis or a database
# Structure: {session_id: {"access_token": "...", "refresh_token": "...", "user": {...}}}
SESSIONS: Dict[str, Dict] = {}

# PKCE code verifier storage
# Structure: {state: code_verifier}
PKCE_STORE: Dict[str, str] = {}


def create_session(access_token: str, refresh_token: Optional[str], user_info: Dict) -> str:
    """Create a new session and return session ID."""
    session_id = str(uuid.uuid4())
    SESSIONS[session_id] = {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": user_info,
    }
    return session_id


def get_session(session_id: Optional[str]) -> Optional[Dict]:
    """Retrieve session data by session ID."""
    if not session_id:
        return None
    return SESSIONS.get(session_id)


def delete_session(session_id: str) -> None:
    """Delete a session from the store."""
    if session_id in SESSIONS:
        del SESSIONS[session_id]


async def get_authorization_url() -> tuple[str, str]:
    """Generate Microsoft OAuth2 authorization URL with PKCE."""
    code_verifier = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode('utf-8').rstrip('=')
    code_challenge = base64.urlsafe_b64encode(
        hashlib.sha256(code_verifier.encode('utf-8')).digest()
    ).decode('utf-8').rstrip('=')
    
    state = secrets.token_urlsafe(32)
    PKCE_STORE[state] = code_verifier
    
    # Build the authorization URL with all required parameters
    params = {
        "client_id": settings.MICROSOFT_CLIENT_ID,
        "response_type": "code",  # Authorization code flow
        "redirect_uri": settings.MICROSOFT_REDIRECT_URI,
        "scope": " ".join(settings.OAUTH_SCOPES),  # Scopes joined with spaces
        "response_mode": "query",  # Microsoft will send code as query parameter
        "state": state,  # CSRF protection token
        "code_challenge": code_challenge,
        "code_challenge_method": "S256",  # SHA256
    }
    
    authorization_url = f"{settings.MICROSOFT_AUTHORIZE_ENDPOINT}?{urlencode(params)}"
    return authorization_url, state


async def exchange_code_for_tokens(code: str, state: str) -> Dict:
    """
    Exchange the authorization code for access and refresh tokens using PKCE.
    
    Args:
        code: The authorization code received from Microsoft
        state: The state parameter (used to retrieve PKCE code_verifier)
    
    Returns:
        Dictionary containing access_token, refresh_token, id_token, etc.
    
    Raises:
        HTTPException: If the token exchange fails
    """
    code_verifier = PKCE_STORE.pop(state, None)
    
    if not code_verifier:
        raise HTTPException(
            status_code=400,
            detail="Session expired. Please log in again."
        )
    
    token_data = {
        "client_id": settings.MICROSOFT_CLIENT_ID,
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": settings.MICROSOFT_REDIRECT_URI,
        "code_verifier": code_verifier,
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                settings.MICROSOFT_TOKEN_ENDPOINT,
                data=token_data,
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            try:
                error_detail = e.response.json()
            except:
                error_detail = e.response.text
            
            raise HTTPException(
                status_code=400,
                detail=f"Token exchange failed: {error_detail}"
            )
        except httpx.HTTPError as e:
            raise HTTPException(
                status_code=500,
                detail="Network error during authentication"
            )


async def get_user_info(access_token: str) -> Dict:
    """Fetch user information from Microsoft Graph API."""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"{settings.MICROSOFT_GRAPH_ENDPOINT}/me",
                headers={"Authorization": f"Bearer {access_token}"},
            )
            response.raise_for_status()
            user_data = response.json()
            
            return {
                "id": user_data.get("id"),
                "name": user_data.get("displayName"),
                "email": user_data.get("mail") or user_data.get("userPrincipalName"),
            }
        except httpx.HTTPError as e:
            raise HTTPException(
                status_code=400,
                detail="Failed to fetch user info"
            )


def verify_state(state: str) -> bool:
    """Verify PKCE state was registered."""
    return state in PKCE_STORE


def get_session_from_request(request: Request) -> Optional[Dict]:
    """Extract session data from request cookies."""
    session_id = request.cookies.get("session_id")
    return get_session(session_id)
