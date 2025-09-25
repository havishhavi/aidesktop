"""
Repository interface definitions.
Abstract base classes that define contracts for data access operations.
"""

from abc import ABC, abstractmethod
from typing import Optional, List
from sqlalchemy.orm import Session

from ..models.user import User


class IUserRepository(ABC):
    """
    Abstract interface for User repository operations.
    Defines contract for user data access layer.
    """
    
    @abstractmethod
    def __init__(self, db: Session):
        """Initialize repository with database session."""
        pass
    
    @abstractmethod
    async def get_by_id(self, user_id: int) -> Optional[User]:
        """
        Get user by ID.
        
        Args:
            user_id: The user's unique identifier
            
        Returns:
            User model if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def get_by_email(self, email: str) -> Optional[User]:
        """
        Get user by email address.
        
        Args:
            email: The user's email address
            
        Returns:
            User model if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def get_by_sso_id(self, sso_provider: str, sso_id: str) -> Optional[User]:
        """
        Get user by SSO provider and ID.
        
        Args:
            sso_provider: The SSO provider (e.g., 'google')
            sso_id: The SSO provider's user ID
            
        Returns:
            User model if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def create(self, user_data: dict) -> User:
        """
        Create a new user.
        
        Args:
            user_data: Dictionary containing user information
            
        Returns:
            Created user model
            
        Raises:
            ConflictException: If user with email already exists
            ValidationException: If user data is invalid
        """
        pass
    
    @abstractmethod
    async def update(self, user_id: int, update_data: dict) -> Optional[User]:
        """
        Update an existing user.
        
        Args:
            user_id: The user's unique identifier
            update_data: Dictionary containing fields to update
            
        Returns:
            Updated user model if found, None otherwise
            
        Raises:
            ValidationException: If update data is invalid
        """
        pass
    
    @abstractmethod
    async def delete(self, user_id: int) -> bool:
        """
        Delete a user by ID.
        
        Args:
            user_id: The user's unique identifier
            
        Returns:
            True if user was deleted, False if not found
        """
        pass
    
    @abstractmethod
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[User]:
        """
        Get paginated list of users.
        
        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of user models
        """
        pass
    
    @abstractmethod
    async def email_exists(self, email: str) -> bool:
        """
        Check if email already exists in database.
        
        Args:
            email: Email address to check
            
        Returns:
            True if email exists, False otherwise
        """
        pass
    
    @abstractmethod
    async def count(self) -> int:
        """
        Get total count of users.
        
        Returns:
            Total number of users in database
        """
        pass