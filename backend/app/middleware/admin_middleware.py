"""
Admin access middleware and decorators for RBAC system
"""
import logging
from functools import wraps
from typing import Optional

from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.middleware.auth_middleware import get_current_user
from app.models.user import User, UserType
from app.auth.jwt_handler import decode_token
from app.exceptions.auth_exceptions import InvalidCredentialsException

logger = logging.getLogger(__name__)
security = HTTPBearer()

def require_admin(current_user: User = Depends(get_current_user)):
    """Middleware to require admin access"""
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )
    
    if not current_user.is_admin():
        logger.warning(f"Non-admin user {current_user.email} attempted admin access")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    return current_user

def require_user_or_admin(current_user: User = Depends(get_current_user)):
    """Middleware for endpoints accessible by both users and admins"""
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )
    
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive"
        )
    
    return current_user

def require_permission(permission: str):
    """Decorator to require specific permission"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Extract current_user from kwargs (should be injected by dependency)
            current_user = kwargs.get('current_user')
            if not current_user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Authentication required"
                )
            
            if not current_user.has_permission(permission):
                logger.warning(f"User {current_user.email} lacks permission: {permission}")
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Permission '{permission}' required"
                )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator

def require_admin_portal_login():
    """Decorator to ensure user logged in through admin portal"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # This would require modifying the token to include login portal info
            # For now, we'll just check if user is admin
            current_user = kwargs.get('current_user')
            if not current_user or not current_user.is_admin():
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Admin portal access required"
                )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator

class AdminAccessControl:
    """Class-based approach for admin access control"""
    
    @staticmethod
    def check_admin_access(user: User) -> bool:
        """Check if user has admin access"""
        return user and user.is_active and user.is_admin()
    
    @staticmethod
    def check_user_permission(user: User, permission: str) -> bool:
        """Check if user has specific permission"""
        return user and user.is_active and user.has_permission(permission)
    
    @staticmethod
    def validate_admin_operation(user: User, operation: str) -> None:
        """Validate admin operation and raise exception if not allowed"""
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required"
            )
        
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is inactive"
            )
        
        if not user.is_admin():
            logger.warning(f"Non-admin user {user.email} attempted operation: {operation}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Admin access required for operation: {operation}"
            )

# Convenience functions for common permission checks
def can_manage_users(current_user: User = Depends(require_admin)):
    """Check if user can manage other users"""
    AdminAccessControl.validate_admin_operation(current_user, "user_management")
    return current_user

def can_manage_settings(current_user: User = Depends(require_admin)):
    """Check if user can manage system settings"""
    AdminAccessControl.validate_admin_operation(current_user, "settings_management")
    return current_user

def can_view_admin_dashboard(current_user: User = Depends(require_admin)):
    """Check if user can view admin dashboard"""
    AdminAccessControl.validate_admin_operation(current_user, "admin_dashboard")
    return current_user