"""
Service interface definitions.
Abstract base classes that define contracts for business logic operations.
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List

from ..models.user import User
from ..schemas.user import UserCreate, UserLogin, UserUpdate
from ..interfaces.repository import IUserRepository


class IUserService(ABC):
    """
    Abstract interface for User service operations.
    Defines contract for user business logic layer with repository injection.
    """
    
    @abstractmethod
    async def get_user_by_id(self, user_id: int, user_repo: IUserRepository) -> Optional[User]:
        """
        Get user by ID with business logic validation.
        
        Args:
            user_id: The user's unique identifier
            user_repo: Repository instance for data access
            
        Returns:
            User model if found and accessible
        """
        pass
    
    @abstractmethod
    async def get_user_by_email(self, email: str, user_repo: IUserRepository) -> Optional[User]:
        """
        Get user by email with business logic validation.
        
        Args:
            email: The user's email address
            user_repo: Repository instance for data access
            
        Returns:
            User model if found and accessible
        """
        pass
    
    @abstractmethod
    async def create_user(self, user_data: UserCreate, user_repo: IUserRepository) -> User:
        """
        Create new user with business logic validation.
        
        Args:
            user_data: User creation data
            user_repo: Repository instance for data access
            
        Returns:
            Created user model
        """
        pass
    
    @abstractmethod
    async def update_user(self, user_id: int, update_data: UserUpdate, user_repo: IUserRepository) -> User:
        """
        Update user with business logic validation.
        
        Args:
            user_id: The user's unique identifier
            update_data: User update data
            user_repo: Repository instance for data access
            
        Returns:
            Updated user model
        """
        pass
    
    @abstractmethod
    async def delete_user(self, user_id: int, user_repo: IUserRepository) -> bool:
        """
        Delete user with business logic validation.
        
        Args:
            user_id: The user's unique identifier
            user_repo: Repository instance for data access
            
        Returns:
            True if deleted successfully
        """
        pass
    
    @abstractmethod
    async def get_users(self, skip: int = 0, limit: int = 100, user_repo: IUserRepository = None) -> List[User]:
        """
        Get paginated list of users with business logic filtering.
        
        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return
            user_repo: Repository instance for data access
            
        Returns:
            List of accessible user models
        """
        pass


class IAuthService(ABC):
    """
    Abstract interface for Authentication service operations.
    Defines contract for authentication and authorization business logic.
    """
    
    @abstractmethod
    async def register_user(self, user_data: UserCreate, user_repo: IUserRepository) -> Dict[str, Any]:
        """
        Register new user with authentication setup.
        
        Args:
            user_data: User registration data
            user_repo: Repository instance for data access
            
        Returns:
            Dictionary with user info and authentication tokens
        """
        pass
    
    @abstractmethod
    async def authenticate_user(self, login_data: UserLogin, user_repo: IUserRepository) -> Dict[str, Any]:
        """
        Authenticate user credentials and generate tokens.
        
        Args:
            login_data: User login credentials
            user_repo: Repository instance for data access
            
        Returns:
            Dictionary with user info and authentication tokens
        """
        pass
    
    @abstractmethod
    async def authenticate_sso_user(self, sso_data: Dict[str, Any], user_repo: IUserRepository) -> Dict[str, Any]:
        """
        Authenticate or create user via SSO provider.
        
        Args:
            sso_data: SSO provider user data
            user_repo: Repository instance for data access
            
        Returns:
            Dictionary with user info and authentication tokens
        """
        pass
    
    @abstractmethod
    async def refresh_token(self, refresh_token: str, user_repo: IUserRepository) -> Dict[str, str]:
        """
        Refresh authentication token.
        
        Args:
            refresh_token: Valid refresh token
            user_repo: Repository instance for data access
            
        Returns:
            Dictionary with new access and refresh tokens
        """
        pass
    
    @abstractmethod
    async def verify_token(self, token: str, user_repo: IUserRepository) -> Optional[Dict[str, Any]]:
        """
        Verify and decode authentication token.
        
        Args:
            token: JWT token to verify
            user_repo: Repository instance for data access
            
        Returns:
            Token payload if valid, None otherwise
        """
        pass
    
    @abstractmethod
    async def logout_user(self, user_id: int, token: str) -> bool:
        """
        Logout user and invalidate tokens.
        
        Args:
            user_id: The user's unique identifier
            token: Token to invalidate
            
        Returns:
            True if logout successful
        """
        pass
    
    @abstractmethod
    async def change_password(self, user_id: int, old_password: str, new_password: str, user_repo: IUserRepository) -> bool:
        """
        Change user password with validation.
        
        Args:
            user_id: The user's unique identifier
            old_password: Current password
            new_password: New password
            user_repo: Repository instance for data access
            
        Returns:
            True if password changed successfully
            
        Raises:
            AuthenticationException: If old password is incorrect
            ValidationException: If new password doesn't meet requirements
        """
        pass