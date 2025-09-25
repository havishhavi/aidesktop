"""
User repository implementation.
Handles all database operations for User model following Repository pattern.
"""

from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
import logging

from ..interfaces.repository import IUserRepository
from ..models.user import User
from ..exceptions import ConflictException, ValidationException, DatabaseException, NotFoundException


logger = logging.getLogger(__name__)


class UserRepository(IUserRepository):
    """
    Concrete implementation of User repository.
    Handles all database operations for User model with proper error handling.
    """
    
    def __init__(self, db: Session):
        """
        Initialize repository with database session.
        
        Args:
            db: SQLAlchemy database session
        """
        self.db = db
    
    async def get_by_id(self, user_id: int) -> Optional[User]:
        """
        Get user by ID.
        
        Args:
            user_id: The user's unique identifier
            
        Returns:
            User model if found, None otherwise
            
        Raises:
            DatabaseException: If database error occurs
        """
        try:
            logger.debug(f"Fetching user by ID: {user_id}")
            user = self.db.query(User).filter(User.id == user_id).first()
            return user
        except SQLAlchemyError as e:
            logger.error(f"Database error in get_by_id: {str(e)}")
            raise DatabaseException(f"Failed to fetch user by ID: {user_id}")
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """
        Get user by email address.
        
        Args:
            email: The user's email address
            
        Returns:
            User model if found, None otherwise
            
        Raises:
            DatabaseException: If database error occurs
        """
        try:
            logger.debug(f"Fetching user by email: {email}")
            user = self.db.query(User).filter(User.email == email.lower()).first()
            return user
        except SQLAlchemyError as e:
            logger.error(f"Database error in get_by_email: {str(e)}")
            raise DatabaseException(f"Failed to fetch user by email: {email}")
    
    async def get_by_sso_id(self, sso_provider: str, sso_id: str) -> Optional[User]:
        """
        Get user by SSO provider and ID.
        
        Args:
            sso_provider: The SSO provider (e.g., 'google')
            sso_id: The SSO provider's user ID
            
        Returns:
            User model if found, None otherwise
            
        Raises:
            DatabaseException: If database error occurs
        """
        try:
            logger.debug(f"Fetching user by SSO: {sso_provider}:{sso_id}")
            user = self.db.query(User).filter(
                User.sso_provider == sso_provider,
                User.sso_id == sso_id
            ).first()
            return user
        except SQLAlchemyError as e:
            logger.error(f"Database error in get_by_sso_id: {str(e)}")
            raise DatabaseException(f"Failed to fetch user by SSO: {sso_provider}:{sso_id}")
    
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
            DatabaseException: If database error occurs
        """
        try:
            # Check if email already exists
            if await self.email_exists(user_data.get('email')):
                raise ConflictException(
                    message="User with this email already exists",
                    conflicting_field="email",
                    conflicting_value=user_data.get('email')
                )
            
            # Normalize email
            if 'email' in user_data:
                user_data['email'] = user_data['email'].lower()
            
            logger.debug(f"Creating new user: {user_data.get('email')}")
            user = User(**user_data)
            self.db.add(user)
            self.db.commit()
            self.db.refresh(user)
            
            logger.info(f"User created successfully: {user.id}")
            return user
            
        except ConflictException:
            raise
        except SQLAlchemyError as e:
            self.db.rollback()
            logger.error(f"Database error in create: {str(e)}")
            raise DatabaseException("Failed to create user")
    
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
            ConflictException: If email conflict occurs
            DatabaseException: If database error occurs
        """
        try:
            user = await self.get_by_id(user_id)
            if not user:
                return None
            
            # Check for email conflicts if email is being updated
            if 'email' in update_data and update_data['email'] != user.email:
                if await self.email_exists(update_data['email']):
                    raise ConflictException(
                        message="Email already in use",
                        conflicting_field="email",
                        conflicting_value=update_data['email']
                    )
                update_data['email'] = update_data['email'].lower()
            
            logger.debug(f"Updating user: {user_id}")
            for field, value in update_data.items():
                if hasattr(user, field):
                    setattr(user, field, value)
            
            self.db.commit()
            self.db.refresh(user)
            
            logger.info(f"User updated successfully: {user_id}")
            return user
            
        except (ConflictException, ValidationException):
            raise
        except SQLAlchemyError as e:
            self.db.rollback()
            logger.error(f"Database error in update: {str(e)}")
            raise DatabaseException(f"Failed to update user: {user_id}")
    
    async def delete(self, user_id: int) -> bool:
        """
        Delete a user by ID.
        
        Args:
            user_id: The user's unique identifier
            
        Returns:
            True if user was deleted, False if not found
            
        Raises:
            DatabaseException: If database error occurs
        """
        try:
            user = await self.get_by_id(user_id)
            if not user:
                return False
            
            logger.debug(f"Deleting user: {user_id}")
            self.db.delete(user)
            self.db.commit()
            
            logger.info(f"User deleted successfully: {user_id}")
            return True
            
        except SQLAlchemyError as e:
            self.db.rollback()
            logger.error(f"Database error in delete: {str(e)}")
            raise DatabaseException(f"Failed to delete user: {user_id}")
    
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[User]:
        """
        Get paginated list of users.
        
        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of user models
            
        Raises:
            DatabaseException: If database error occurs
        """
        try:
            logger.debug(f"Fetching users: skip={skip}, limit={limit}")
            users = self.db.query(User).offset(skip).limit(limit).all()
            return users
        except SQLAlchemyError as e:
            logger.error(f"Database error in get_all: {str(e)}")
            raise DatabaseException("Failed to fetch users list")
    
    async def email_exists(self, email: str) -> bool:
        """
        Check if email already exists in database.
        
        Args:
            email: Email address to check
            
        Returns:
            True if email exists, False otherwise
            
        Raises:
            DatabaseException: If database error occurs
        """
        try:
            if not email:
                return False
                
            logger.debug(f"Checking email existence: {email}")
            exists = self.db.query(User).filter(User.email == email.lower()).first() is not None
            return exists
        except SQLAlchemyError as e:
            logger.error(f"Database error in email_exists: {str(e)}")
            raise DatabaseException(f"Failed to check email existence: {email}")
    
    async def count(self) -> int:
        """
        Get total count of users.
        
        Returns:
            Total number of users in database
            
        Raises:
            DatabaseException: If database error occurs
        """
        try:
            logger.debug("Getting user count")
            count = self.db.query(User).count()
            return count
        except SQLAlchemyError as e:
            logger.error(f"Database error in count: {str(e)}")
            raise DatabaseException("Failed to get user count")