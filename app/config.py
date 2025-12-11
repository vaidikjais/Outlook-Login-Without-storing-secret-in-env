"""
Configuration module for the application.
Loads environment variables and provides settings for OAuth2 and Microsoft Graph.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings:
    """Application settings loaded from environment variables."""
    
    # Microsoft OAuth2 Settings
    MICROSOFT_CLIENT_ID: str = os.getenv("MICROSOFT_CLIENT_ID", "")
    MICROSOFT_CLIENT_SECRET: str = os.getenv("MICROSOFT_CLIENT_SECRET", "")
    MICROSOFT_TENANT: str = os.getenv("MICROSOFT_TENANT", "common")
    MICROSOFT_REDIRECT_URI: str = os.getenv("MICROSOFT_REDIRECT_URI", "http://localhost:8000/auth/callback")
    
    # Application Settings
    API_BASE_URL: str = os.getenv("API_BASE_URL", "http://localhost:8000")
    
    # Microsoft Identity Platform Endpoints
    MICROSOFT_AUTHORITY: str = f"https://login.microsoftonline.com/{MICROSOFT_TENANT}"
    MICROSOFT_AUTHORIZE_ENDPOINT: str = f"{MICROSOFT_AUTHORITY}/oauth2/v2.0/authorize"
    MICROSOFT_TOKEN_ENDPOINT: str = f"{MICROSOFT_AUTHORITY}/oauth2/v2.0/token"
    
    # Microsoft Graph API
    MICROSOFT_GRAPH_ENDPOINT: str = "https://graph.microsoft.com/v1.0"
    
    # OAuth2 Scopes
    OAUTH_SCOPES: list = [
        "openid",
        "profile",
        "email",
        "offline_access",
        "https://graph.microsoft.com/User.Read",
        "https://graph.microsoft.com/Mail.Read",
    ]
    
    @classmethod
    def validate(cls) -> bool:
        """Validate that required settings are present."""
        if not cls.MICROSOFT_CLIENT_ID or not cls.MICROSOFT_CLIENT_SECRET:
            raise ValueError(
                "Missing required environment variables. "
                "Please set MICROSOFT_CLIENT_ID and MICROSOFT_CLIENT_SECRET in .env file."
            )
        return True


# Create a global settings instance
settings = Settings()
