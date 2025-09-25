from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from dependency_injector.wiring import inject, Provide
from typing import List

from ..database import get_db
from ..schemas.user import UserResponse, UserUpdate
from ..models.user import User
from ..services.user_service import UserService
from ..repositories.user_repository import UserRepository
from ..middleware.auth_middleware import get_current_active_user
from ..core.container import Container

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    current_user: User = Depends(get_current_active_user)
):
    """Get current user's profile."""
    return current_user

@router.get("/{user_id}", response_model=UserResponse)
@inject
async def get_user_by_id(
    user_id: int,
    db: Session = Depends(get_db),
    user_service: UserService = Depends(Provide[Container.user_service]),
    current_user: User = Depends(get_current_active_user)  # Ensure authenticated
):
    """Get user by ID with hybrid dependency approach."""
    # Create repository instance with FastAPI session
    user_repo = UserRepository(db)
    
    # Use service with injected repository
    user = await user_service.get_user_by_id(user_id, user_repo)
    return user

@router.get("/email/{email}", response_model=UserResponse)
@inject
async def get_user_by_email(
    email: str,
    db: Session = Depends(get_db),
    user_service: UserService = Depends(Provide[Container.user_service]),
    current_user: User = Depends(get_current_active_user)  # Ensure authenticated
):
    """Get user by email with hybrid dependency approach."""
    # Create repository instance with FastAPI session
    user_repo = UserRepository(db)
    
    # Use service with injected repository
    user = await user_service.get_user_by_email(email, user_repo)
    return user

@router.get("/", response_model=List[UserResponse])
@inject
async def get_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    user_service: UserService = Depends(Provide[Container.user_service]),
    current_user: User = Depends(get_current_active_user)  # Ensure authenticated
):
    """Get paginated list of users with hybrid dependency approach."""
    # Create repository instance with FastAPI session
    user_repo = UserRepository(db)
    
    # Use service with injected repository
    users = await user_service.get_users(skip, limit, user_repo)
    return users

@router.put("/me", response_model=UserResponse)
@inject
async def update_current_user_profile(
    user_update: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    user_service: UserService = Depends(Provide[Container.user_service])
):
    """Update current user's profile with hybrid dependency approach."""
    # Create repository instance with FastAPI session
    user_repo = UserRepository(db)
    
    # Convert Pydantic model to dict for service
    update_data = user_update.dict(exclude_unset=True)
    
    # Use service with injected repository
    updated_user = await user_service.update_user(current_user.id, update_data, user_repo)
    return updated_user

@router.put("/{user_id}", response_model=UserResponse)
@inject
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    db: Session = Depends(get_db),
    user_service: UserService = Depends(Provide[Container.user_service]),
    current_user: User = Depends(get_current_active_user)  # Ensure authenticated
):
    """Update user by ID with hybrid dependency approach."""
    # Create repository instance with FastAPI session
    user_repo = UserRepository(db)
    
    # Convert Pydantic model to dict for service
    update_data = user_update.dict(exclude_unset=True)
    
    # Use service with injected repository
    updated_user = await user_service.update_user(user_id, update_data, user_repo)
    return updated_user

@router.delete("/me")
@inject
async def deactivate_current_user(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    user_service: UserService = Depends(Provide[Container.user_service])
):
    """Deactivate current user's account with hybrid dependency approach."""
    # Create repository instance with FastAPI session
    user_repo = UserRepository(db)
    
    # Use service with injected repository
    await user_service.delete_user(current_user.id, user_repo)
    return {"message": "Account deactivated successfully", "success": True}

@router.delete("/{user_id}")
@inject
async def deactivate_user(
    user_id: int,
    db: Session = Depends(get_db),
    user_service: UserService = Depends(Provide[Container.user_service]),
    current_user: User = Depends(get_current_active_user)  # Ensure authenticated
):
    """Deactivate user by ID with hybrid dependency approach."""
    # Create repository instance with FastAPI session
    user_repo = UserRepository(db)
    
    # Use service with injected repository
    await user_service.delete_user(user_id, user_repo)
    return {"message": "User deactivated successfully", "success": True}