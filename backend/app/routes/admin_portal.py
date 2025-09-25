"""
Admin portal routes for user management and system administration
"""
import logging
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.repositories.user_repository import UserRepository
from app.middleware.admin_middleware import require_admin, can_manage_users, can_manage_settings
from app.models.user import User, UserType
from app.schemas.user import UserResponse, UserCreate, UserUpdate
from app.services.auth_service import AuthService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/admin", tags=["Admin Portal"])

# User Management Routes
@router.get("/users", response_model=List[UserResponse])
async def get_all_users(
    skip: int = Query(0, ge=0, description="Number of users to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of users to return"),
    user_type: Optional[str] = Query(None, description="Filter by user type (admin/user)"),
    search: Optional[str] = Query(None, description="Search by email, username, or name"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    current_admin = Depends(can_manage_users),
    db: Session = Depends(get_db)
):
    """Get all users with pagination and filtering"""
    try:
        logger.info(f"Admin {current_admin.email} retrieving users list")
        
        user_repo = UserRepository(db)
        
        filters = {}
        if user_type:
            filters['user_type'] = user_type
        if is_active is not None:
            filters['is_active'] = is_active
        if search:
            filters['search'] = search
        
        users = await user_repo.get_all_users_with_filters(
            skip=skip,
            limit=limit,
            filters=filters
        )
        
        return [UserResponse.from_orm(user) for user in users]
        
    except Exception as e:
        logger.error(f"Error retrieving users: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve users"
        )

@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user_by_id(
    user_id: int,
    current_admin = Depends(can_manage_users),
    db: Session = Depends(get_db)
):
    """Get specific user by ID"""
    try:
        logger.info(f"Admin {current_admin.email} retrieving user {user_id}")
        
        user_repo = UserRepository(db)
        user = await user_repo.get_by_id(user_id)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        return UserResponse.from_orm(user)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving user {user_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve user"
        )

@router.put("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    current_admin = Depends(can_manage_users),
    db: Session = Depends(get_db)
):
    """Update user information"""
    try:
        logger.info(f"Admin {current_admin.email} updating user {user_id}")
        
        user_repo = UserRepository(db)
        
        # Check if user exists
        existing_user = await user_repo.get_by_id(user_id)
        if not existing_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Prevent admin from demoting themselves
        if existing_user.id == current_admin.id and user_update.user_type == UserType.USER.value:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You cannot demote yourself from admin"
            )
        
        # Update user
        update_data = user_update.dict(exclude_unset=True)
        updated_user = await user_repo.update(user_id, update_data)
        
        logger.info(f"User {user_id} updated successfully by admin {current_admin.email}")
        return UserResponse.from_orm(updated_user)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating user {user_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update user"
        )

@router.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    current_admin = Depends(can_manage_users),
    db: Session = Depends(get_db)
):
    """Delete user (soft delete by deactivating)"""
    try:
        logger.info(f"Admin {current_admin.email} deleting user {user_id}")
        
        user_repo = UserRepository(db)
        
        # Check if user exists
        existing_user = await user_repo.get_by_id(user_id)
        if not existing_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Prevent admin from deleting themselves
        if existing_user.id == current_admin.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You cannot delete yourself"
            )
        
        # Soft delete by deactivating
        await user_repo.update(user_id, {"is_active": False})
        
        logger.info(f"User {user_id} deactivated by admin {current_admin.email}")
        return {"message": "User deactivated successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting user {user_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete user"
        )

@router.post("/users/{user_id}/activate")
async def activate_user(
    user_id: int,
    current_admin = Depends(can_manage_users),
    db: Session = Depends(get_db)
):
    """Activate deactivated user"""
    try:
        logger.info(f"Admin {current_admin.email} activating user {user_id}")
        
        user_repo = UserRepository(db)
        
        # Check if user exists
        existing_user = await user_repo.get_by_id(user_id)
        if not existing_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Activate user
        await user_repo.update(user_id, {"is_active": True})
        
        logger.info(f"User {user_id} activated by admin {current_admin.email}")
        return {"message": "User activated successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error activating user {user_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to activate user"
        )

# System Statistics and Dashboard
@router.get("/dashboard/stats")
async def get_admin_dashboard_stats(
    current_admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Get admin dashboard statistics"""
    try:
        logger.info(f"Admin {current_admin.email} accessing dashboard stats")
        
        user_repo = UserRepository(db)
        
        # Get user statistics
        total_users = await user_repo.count_users()
        active_users = await user_repo.count_users(filters={"is_active": True})
        admin_users = await user_repo.count_users(filters={"user_type": "admin"})
        sso_users = await user_repo.count_users(filters={"is_sso_user": True})
        verified_users = await user_repo.count_users(filters={"is_verified": True})
        
        # Recent user registrations (last 30 days)
        recent_users = await user_repo.get_recent_users(days=30)
        
        stats = {
            "users": {
                "total": total_users,
                "active": active_users,
                "inactive": total_users - active_users,
                "admins": admin_users,
                "regular_users": total_users - admin_users,
                "sso_users": sso_users,
                "verified": verified_users,
                "recent_registrations": len(recent_users)
            },
            "system": {
                "admin_user": {
                    "email": current_admin.email,
                    "login_time": "current_session"  # Would be from JWT in real implementation
                }
            }
        }
        
        return stats
        
    except Exception as e:
        logger.error(f"Error getting dashboard stats: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get dashboard statistics"
        )

# System Settings (placeholder)
@router.get("/settings")
async def get_system_settings(
    current_admin = Depends(can_manage_settings)
):
    """Get system settings"""
    try:
        # Placeholder for system settings
        settings = {
            "user_registration": {
                "enabled": True,
                "email_verification_required": False,
                "default_user_type": "user"
            },
            "security": {
                "password_min_length": 8,
                "session_timeout": 24,  # hours
                "max_login_attempts": 5
            },
            "features": {
                "sso_enabled": True,
                "admin_approval_required": False
            }
        }
        
        return settings
        
    except Exception as e:
        logger.error(f"Error getting system settings: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get system settings"
        )

@router.put("/settings")
async def update_system_settings(
    settings_update: dict,
    current_admin = Depends(can_manage_settings)
):
    """Update system settings"""
    try:
        logger.info(f"Admin {current_admin.email} updating system settings")
        
        # Placeholder for updating system settings
        # In real implementation, this would update a settings table or configuration
        
        return {"message": "System settings updated successfully"}
        
    except Exception as e:
        logger.error(f"Error updating system settings: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update system settings"
        )