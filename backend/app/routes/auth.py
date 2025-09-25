from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from dependency_injector.wiring import inject, Provide

from ..database import get_db
from ..schemas.auth import (
    UserRegistration, AuthResponse, TokenRefreshRequest, 
    TokenRefreshResponse, SSOAuthRequest, PasswordChangeRequest, 
    PasswordChangeResponse, LogoutResponse
)
from ..schemas.user import UserLogin
from ..services.auth_service import AuthService
from ..repositories.user_repository import UserRepository
from ..core.container import Container
from ..exceptions.handlers import app_exception_handler

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
@inject
async def register(
    user_data: UserRegistration,
    db: Session = Depends(get_db),
    auth_service: AuthService = Depends(Provide[Container.auth_service])
):
    """Register a new user with hybrid dependency approach."""
    # Create repository instance with FastAPI session
    user_repo = UserRepository(db)
    
    # Use service with injected repository
    result = await auth_service.register_user(user_data, user_repo)
    return result

@router.post("/login", response_model=AuthResponse)
@inject
async def login(
    user_credentials: UserLogin,
    db: Session = Depends(get_db),
    auth_service: AuthService = Depends(Provide[Container.auth_service])
):
    """Authenticate user and return tokens with hybrid dependency approach."""
    # Create repository instance with FastAPI session
    user_repo = UserRepository(db)
    
    # Use service with injected repository
    result = await auth_service.authenticate_user(user_credentials, user_repo)
    return result

@router.post("/refresh", response_model=TokenRefreshResponse)
@inject
async def refresh_token(
    token_data: TokenRefreshRequest,
    db: Session = Depends(get_db),
    auth_service: AuthService = Depends(Provide[Container.auth_service])
):
    """Refresh access token using refresh token with hybrid dependency approach."""
    # Create repository instance with FastAPI session
    user_repo = UserRepository(db)
    
    # Use service with injected repository
    result = await auth_service.refresh_token(token_data.refresh_token, user_repo)
    return result

@router.post("/sso", response_model=AuthResponse)
@inject
async def sso_authenticate(
    sso_data: SSOAuthRequest,
    db: Session = Depends(get_db),
    auth_service: AuthService = Depends(Provide[Container.auth_service])
):
    """Authenticate or create user via SSO provider with hybrid dependency approach."""
    # Create repository instance with FastAPI session
    user_repo = UserRepository(db)
    
    # Convert to dictionary format expected by service
    sso_dict = {
        "email": sso_data.email,
        "sso_provider": sso_data.sso_provider,
        "sso_id": sso_data.sso_id,
        "full_name": sso_data.full_name,
        "profile_picture": sso_data.profile_picture
    }
    
    # Use service with injected repository
    result = await auth_service.authenticate_sso_user(sso_dict, user_repo)
    return result

@router.post("/change-password", response_model=PasswordChangeResponse)
@inject
async def change_password(
    password_data: PasswordChangeRequest,
    user_id: int,  # This would typically come from JWT token middleware
    db: Session = Depends(get_db),
    auth_service: AuthService = Depends(Provide[Container.auth_service])
):
    """Change user password with hybrid dependency approach."""
    # Create repository instance with FastAPI session
    user_repo = UserRepository(db)
    
    # Use service with injected repository
    success = await auth_service.change_password(
        user_id, 
        password_data.old_password, 
        password_data.new_password, 
        user_repo
    )
    
    return PasswordChangeResponse(success=success)

@router.post("/logout", response_model=LogoutResponse)
async def logout(
    user_id: int,  # This would typically come from JWT token middleware
    token: str     # This would typically come from Authorization header
):
    """Logout user and invalidate tokens."""
    # In a production app, you might want to maintain a token blacklist
    # For now, we just return success as the client will discard the token
    return LogoutResponse()