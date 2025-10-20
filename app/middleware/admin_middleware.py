"""
Admin Authentication Middleware
"""
from fastapi import HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
import logging
from app.utils.jwt_utils import verify_access_token
from app.database import Database

logger = logging.getLogger(__name__)
security = HTTPBearer()

# Admin emails and domains
ADMIN_EMAILS = [
    "mominabuzaid8@gmail.com",  # Specific admin emails
   "mohammedkalam1995@gmail.com"
    # Add more specific admin emails as needed
]

# Admin domains - anyone with these domains can access admin
ADMIN_DOMAINS = [
    "understandquran.com",
    # Add more admin domains as needed
]


def is_admin_email(email: str) -> bool:
    """
    Check if email is an admin email
    - Either in ADMIN_EMAILS list
    - Or has an ADMIN_DOMAINS domain
    """
    if not email:
        return False

    # Check if email is in admin list
    if email in ADMIN_EMAILS:
        return True

    # Check if email domain is in admin domains
    email_domain = email.split('@')[-1] if '@' in email else ''
    if email_domain in ADMIN_DOMAINS:
        return True

    return False


async def verify_admin(credentials: HTTPAuthorizationCredentials) -> dict:
    """
    Verify that the user is an admin
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )

    token = credentials.credentials

    # Verify JWT token
    payload = verify_access_token(token)

    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )

    user_id = payload.get("user_id")
    email = payload.get("sub")

    # Check if user is admin
    if not is_admin_email(email):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required. Only @understandquran.com emails or authorized admins can access."
        )

    return payload


async def get_admin_user(credentials: HTTPAuthorizationCredentials = None) -> dict:
    """
    Dependency to get current admin user
    """
    return await verify_admin(credentials)
