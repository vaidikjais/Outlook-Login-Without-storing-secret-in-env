"""
Services module for calling Microsoft Graph API.
Provides functions to fetch user data and emails.
"""

from typing import Dict, List, Optional

import httpx
from fastapi import HTTPException

from app.config import settings


async def fetch_user_profile(access_token: str) -> Dict:
    """Fetch user profile from Microsoft Graph."""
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
                "jobTitle": user_data.get("jobTitle"),
                "officeLocation": user_data.get("officeLocation"),
            }
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 401:
                raise HTTPException(status_code=401, detail="Token expired or invalid")
            raise HTTPException(status_code=e.response.status_code, detail="Failed to fetch profile")
        except httpx.HTTPError as e:
            raise HTTPException(status_code=500, detail="Network error")


async def fetch_user_emails(access_token: str, top: int = 5) -> List[Dict]:
    """Fetch user's recent emails from Microsoft Graph."""
    params = {
        "$top": top,
        "$select": "subject,from,receivedDateTime,hasAttachments,isRead",
        "$orderby": "receivedDateTime desc",
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"{settings.MICROSOFT_GRAPH_ENDPOINT}/me/messages",
                params=params,
                headers={"Authorization": f"Bearer {access_token}"},
            )
            response.raise_for_status()
            data = response.json()
            
            emails = []
            for message in data.get("value", []):
                from_data = message.get("from", {})
                email_address = from_data.get("emailAddress", {})
                sender_name = email_address.get("name", "").strip()
                sender_email = email_address.get("address", "").strip()
                subject = message.get("subject", "").strip()
                
                # Skip emails missing sender email or subject
                if not sender_email or not subject:
                    continue
                
                if not sender_name:
                    sender_name = sender_email.split("@")[0]
                
                email_info = {
                    "subject": subject,
                    "from": {"name": sender_name, "email": sender_email},
                    "receivedDateTime": message.get("receivedDateTime"),
                    "hasAttachments": message.get("hasAttachments", False),
                    "isRead": message.get("isRead", False),
                }
                emails.append(email_info)
            
            return emails
            
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 401:
                raise HTTPException(status_code=401, detail="Token expired or invalid")
            raise HTTPException(status_code=e.response.status_code, detail="Failed to fetch emails")
        except httpx.HTTPError as e:
            raise HTTPException(status_code=500, detail="Network error")

