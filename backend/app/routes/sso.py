from fastapi import APIRouter, Depends, Request, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.auth.jwt_handler import create_access_token
from app.auth.sso_config import oauth
from app.config import settings
import uuid

router = APIRouter(prefix="/auth", tags=["SSO"])

@router.get("/login/google")
async def login_google(request: Request):
    # Create a redirect URI for Google OAuth
    redirect_uri = settings.SSO_REDIRECT_URL
    return await oauth.google.authorize_redirect(request, redirect_uri)

@router.get("/callback/google")
async def auth_callback(request: Request, db: Session = Depends(get_db)):
    # Get the token from Google
    token = await oauth.google.authorize_access_token(request)
    user_info = token.get('userinfo')
    
    if not user_info:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials")
    
    # Check if user exists in database
    email = user_info['email']
    user = db.query(User).filter(User.email == email).first()
    
    # If user doesn't exist, create a new account
    if not user:
        # Split name into first and last name if available
        name = user_info.get('name', '')
        name_parts = name.split(' ', 1)
        first_name = name_parts[0] if len(name_parts) > 0 else ''
        last_name = name_parts[1] if len(name_parts) > 1 else ''
        
        user = User(
            email=email,
            username=email.split('@')[0],
            first_name=first_name,
            last_name=last_name,
            # Generate a random password that the user won't need to use
            password_hash=str(uuid.uuid4()),
            is_sso_user=True
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    
    # Create an access token for the user with USER ID
    access_token = create_access_token(data={
        "sub": str(user.id),
        "type": user.user_type.value
    })
    
    # Create frontend URL for redirect with token
    frontend_url = f"{settings.FRONTEND_URL}/sso-callback?token={access_token}"
    return RedirectResponse(url=frontend_url)