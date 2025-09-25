from fastapi import APIRouter, Depends, Request, HTTPException, status
from fastapi.responses import RedirectResponse
from dependency_injector.wiring import inject, Provide
from sqlalchemy.orm import Session
import logging

from ..auth.sso_config import oauth
from ..config import settings
from ..services.auth_service import AuthService
from ..repositories.user_repository import UserRepository
from ..database import get_db
from ..core.container import Container

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["SSO"])

@router.get("/login/google")
async def login_google(request: Request):
    # Create a redirect URI for Google OAuth
    redirect_uri = settings.SSO_REDIRECT_URL
    return await oauth.google.authorize_redirect(request, redirect_uri)

@router.get("/callback/google")
@inject
async def auth_callback(
    request: Request,
    db: Session = Depends(get_db),
    auth_service: AuthService = Depends(Provide[Container.auth_service])
):
    """Handle Google OAuth callback"""
    try:
        logger.info("Processing Google OAuth callback")
        
        # Get the token from Google
        token = await oauth.google.authorize_access_token(request)
        user_info = token.get('userinfo')
        
        if not user_info:
            logger.error("No user info received from Google")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials"
            )
        
        logger.info(f"Google user info received for: {user_info.get('email')}")
        
        # Prepare SSO data for authentication service (matching LoginSampleApp structure)
        sso_data = {
            "email": user_info['email'],
            "first_name": user_info.get('given_name', ''),
            "last_name": user_info.get('family_name', ''),
            "sso_provider": "google",
            "sso_id": user_info['sub']  # Google's unique user ID
        }
        
        # Create repository instance with FastAPI session
        user_repo = UserRepository(db)
        
        # Authenticate or create user via SSO
        result = await auth_service.authenticate_sso_user(sso_data, user_repo)
        
        # Create frontend URL for redirect with token
        frontend_url = f"{settings.FRONTEND_URL}/sso-callback?token={result['access_token']}&user_id={result['user']['id']}"
        
        logger.info(f"Redirecting to frontend: {frontend_url}")
        return RedirectResponse(url=frontend_url)
        
    except Exception as e:
        logger.error(f"SSO callback error: {str(e)}")
        # Redirect to frontend with error
        error_url = f"{settings.FRONTEND_URL}/login?error=sso_failed"
        return RedirectResponse(url=error_url)