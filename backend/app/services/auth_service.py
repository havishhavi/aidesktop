"""
Authentication service implementation.
Handles authentication and authorization business logic.
"""

from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import logging

from ..interfaces.service import IAuthService
from ..interfaces.repository import IUserRepository
from ..models.user import User
from ..schemas.user import UserCreate, UserLogin
from ..exceptions import AuthenticationException, ValidationException, ConflictException
from ..auth.password_utils import hash_password, verify_password
from ..auth.jwt_handler import (
    create_access_token, 
    create_refresh_token, 
    verify_token, 
    verify_refresh_token
)


logger = logging.getLogger(__name__)


class AuthService(IAuthService):
    """
    Authentication service implementation with business logic validation.
    Follows Single Responsibility Principle by handling only auth-related logic.
    Uses hybrid dependency approach - repositories injected per method call.
    """
    
    def __init__(self):
        """Initialize service without dependencies."""
        pass
    
    async def register_user(self, user_data: UserCreate, user_repo: IUserRepository) -> Dict[str, Any]:
        """
        Register new user with authentication setup.
        
        Args:
            user_data: User registration data
            user_repo: Repository for user data access
            
        Returns:
            Dictionary with user info and authentication tokens
            
        Raises:
            ConflictException: If user already exists
            ValidationException: If registration data is invalid
        """
        logger.info(f"Registering user: {user_data.email}")
        
        # Check if user already exists
        existing_user = await user_repo.get_by_email(user_data.email)
        if existing_user:
            raise ConflictException(
                message="User with this email already exists",
                conflicting_field="email",
                conflicting_value=user_data.email
            )
        
        # Validate password
        if not user_data.password:
            raise ValidationException("Password is required for registration")
        
        self._validate_password(user_data.password)
        
        # Create user data with new field names to match LoginSampleApp
        user_dict = {
            "email": user_data.email.lower().strip(),
            "username": user_data.username,
            "password_hash": hash_password(user_data.password),
            "first_name": user_data.first_name,
            "last_name": user_data.last_name,
            "is_active": True,
            "is_verified": False,
            "is_sso_user": False,
            "created_at": datetime.utcnow()
        }
        
        # Create user
        user = await user_repo.create(user_dict)
        
        # Generate tokens
        access_token = create_access_token(data={"sub": user.email})
        refresh_token = create_refresh_token(data={"sub": user.email})
        
        logger.info(f"User registered successfully: {user.email}")
        
        return {
            "user": {
                "id": user.id,
                "email": user.email,
                "username": user.username,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "is_active": user.is_active,
                "is_verified": user.is_verified,
                "created_at": user.created_at
            },
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }
    
    async def authenticate_user(self, login_data: UserLogin, user_repo: IUserRepository) -> Dict[str, Any]:
        """
        Authenticate user credentials and generate tokens.
        
        Args:
            login_data: User login credentials
            user_repo: Repository for user data access
            
        Returns:
            Dictionary with user info and authentication tokens
            
        Raises:
            AuthenticationException: If credentials are invalid
            ValidationException: If login data is invalid
        """
        if not login_data.email or not login_data.password:
            raise ValidationException("Email and password are required")
        
        logger.info(f"Authenticating user: {login_data.email}")
        
        # Get user by email
        user = await user_repo.get_by_email(login_data.email.lower().strip())
        
        if not user:
            raise AuthenticationException("Invalid email or password")
        
        # Check if user is active
        if not user.is_active:
            raise AuthenticationException("Account is inactive")
        
        # Check if this is an SSO user trying to login with password
        if user.is_sso_user and not user.password_hash:
            raise AuthenticationException("This account uses SSO login. Please use Google Sign In.")
        
        # Verify password
        if not user.password_hash or not verify_password(login_data.password, user.password_hash):
            raise AuthenticationException("Invalid email or password")
        
        # Generate tokens
        access_token = create_access_token(data={"sub": user.email})
        refresh_token = create_refresh_token(data={"sub": user.email})
        
        logger.info(f"User authenticated successfully: {user.email}")
        
        return {
            "user": {
                "id": user.id,
                "email": user.email,
                "username": user.username,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "is_active": user.is_active,
                "is_verified": user.is_verified,
                "created_at": user.created_at
            },
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }
    
    async def authenticate_sso_user(self, sso_data: Dict[str, Any], user_repo: IUserRepository) -> Dict[str, Any]:
        """
        Authenticate or create user via SSO provider.
        
        Args:
            sso_data: SSO provider user data
            user_repo: Repository for user data access
            
        Returns:
            Dictionary with user info and authentication tokens
            
        Raises:
            AuthenticationException: If SSO authentication fails
            ValidationException: If SSO data is invalid
        """
        # Validate required fields
        if "email" not in sso_data or not sso_data["email"]:
            raise ValidationException("Missing required SSO field: email")
        
        email = sso_data["email"].lower().strip()
        sso_provider = sso_data.get("sso_provider", "google")
        sso_id = sso_data.get("sso_id", email)  # Use email as fallback for sso_id
        
        logger.info(f"SSO authentication: {email} via {sso_provider}")
        
        # Try to find user by email
        user = await user_repo.get_by_email(email)
        
        if not user:
            # Create new SSO user
            # Generate a unique username from email
            import time
            username = email.split('@')[0] + str(int(time.time()))[-4:]
            
            user_dict = {
                "email": email,
                "username": username,
                "first_name": sso_data.get("first_name", ""),
                "last_name": sso_data.get("last_name", ""),
                "is_active": True,
                "is_verified": True,  # SSO users are pre-verified
                "is_sso_user": True,
                "created_at": datetime.utcnow()
            }
            
            user = await user_repo.create(user_dict)
        else:
            # Update existing user to mark as SSO user if not already
            if not user.is_sso_user:
                await user_repo.update(user.id, {"is_sso_user": True, "is_verified": True})
        
        # Check if user is active
        if not user.is_active:
            raise AuthenticationException("Account is inactive")
        
        # Generate tokens
        access_token = create_access_token(data={"sub": user.email})
        refresh_token = create_refresh_token(data={"sub": user.email})
        
        logger.info(f"SSO user authenticated successfully: {user.email}")
        
        return {
            "user": {
                "id": user.id,
                "email": user.email,
                "username": user.username,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "is_active": user.is_active,
                "is_verified": user.is_verified,
                "is_sso_user": user.is_sso_user,
                "created_at": user.created_at
            },
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }
    
    async def refresh_token(self, refresh_token: str, user_repo: IUserRepository) -> Dict[str, str]:
        """
        Refresh authentication token.
        
        Args:
            refresh_token: Valid refresh token
            user_repo: Repository for user data access
            
        Returns:
            Dictionary with new access and refresh tokens
            
        Raises:
            AuthenticationException: If refresh token is invalid
        """
        if not refresh_token:
            raise AuthenticationException("Refresh token is required")
        
        # Verify refresh token
        email = verify_refresh_token(refresh_token)
        if not email:
            raise AuthenticationException("Invalid or expired refresh token")
        
        # Verify user still exists and is active
        user = await user_repo.get_by_email(email)
        if not user or not user.is_active:
            raise AuthenticationException("User not found or inactive")
        
        # Generate new tokens
        new_access_token = create_access_token(data={"sub": user.email})
        new_refresh_token = create_refresh_token(data={"sub": user.email})
        
        logger.info(f"Tokens refreshed for user: {user.email}")
        
        return {
            "access_token": new_access_token,
            "refresh_token": new_refresh_token,
            "token_type": "bearer"
        }
    
    async def verify_token(self, token: str, user_repo: IUserRepository) -> Optional[Dict[str, Any]]:
        """
        Verify and decode authentication token.
        
        Args:
            token: JWT token to verify
            user_repo: Repository for user data access
            
        Returns:
            Token payload if valid, None otherwise
        """
        if not token:
            return None
        
        email = verify_token(token)
        if not email:
            return None
        
        # Verify user still exists and is active
        user = await user_repo.get_by_email(email)
        if not user or not user.is_active:
            return None
        
        return {
            "user_id": user.id,
            "email": user.email,
            "is_active": user.is_active
        }
    
    async def logout_user(self, user_id: int, token: str) -> bool:
        """
        Logout user and invalidate tokens.
        Note: In a production app, you might want to maintain a token blacklist.
        
        Args:
            user_id: The user's unique identifier
            token: Token to invalidate
            
        Returns:
            True if logout successful
        """
        logger.info(f"User logged out: {user_id}")
        # In a real implementation, you would add the token to a blacklist
        # For now, we just return True as the client will discard the token
        return True
    
    async def change_password(self, user_id: int, old_password: str, new_password: str, user_repo: IUserRepository) -> bool:
        """
        Change user password with validation.
        
        Args:
            user_id: The user's unique identifier
            old_password: Current password
            new_password: New password
            user_repo: Repository for user data access
            
        Returns:
            True if password changed successfully
            
        Raises:
            AuthenticationException: If old password is incorrect
            ValidationException: If new password doesn't meet requirements
        """
        if not old_password or not new_password:
            raise ValidationException("Both old and new passwords are required")
        
        # Get user
        user = await user_repo.get_by_id(user_id)
        if not user:
            raise AuthenticationException("User not found")
        
        # Verify old password
        if not user.password_hash or not verify_password(old_password, user.password_hash):
            raise AuthenticationException("Current password is incorrect")
        
        # Validate new password
        self._validate_password(new_password)
        
        # Update password
        hashed_new_password = hash_password(new_password)
        await user_repo.update(user_id, {"password_hash": hashed_new_password})
        
        logger.info(f"Password changed for user: {user_id}")
        return True
    
    def _validate_password(self, password: str) -> None:
        """
        Validate password strength.
        
        Args:
            password: Password to validate
            
        Raises:
            ValidationException: If password doesn't meet requirements
        """
        if not password:
            raise ValidationException("Password is required")
        
        if len(password) < 8:
            raise ValidationException("Password must be at least 8 characters long")
        
        if len(password) > 100:
            raise ValidationException("Password cannot exceed 100 characters")
        
        # Additional password strength checks can be added here