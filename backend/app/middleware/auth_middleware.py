from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from dependency_injector.wiring import inject, Provide

from ..database import get_db
from ..models.user import User
from ..services.auth_service import AuthService
from ..services.user_service import UserService
from ..repositories.user_repository import UserRepository
from ..core.container import Container

# HTTP Bearer security scheme
security = HTTPBearer()

@inject
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
    auth_service: AuthService = Depends(Provide[Container.auth_service]),
    user_service: UserService = Depends(Provide[Container.user_service])
) -> User:
    """Get the current authenticated user from JWT token with hybrid dependency approach."""
    token = credentials.credentials
    
    # Create repository instance with FastAPI session
    user_repo = UserRepository(db)
    
    # Verify token using auth service with repository injection
    token_data = await auth_service.verify_token(token, user_repo)
    
    if not token_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Get user by email using user service with repository injection
    user = await user_service.get_user_by_email(token_data["email"], user_repo)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is deactivated"
        )
    
    return user

async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """Get the current active user."""
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    return current_user