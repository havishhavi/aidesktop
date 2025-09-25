"""
User service implementation.
Handles user business logic with repository injection via method parameters.
"""

from typing import Optional, List
import logging
from datetime import datetime

from ..interfaces.service import IUserService
from ..interfaces.repository import IUserRepository
from ..models.user import User
from ..schemas.user import UserCreate, UserUpdate
from ..exceptions import ConflictException, ValidationException, NotFoundException
from ..auth.password_utils import hash_password


logger = logging.getLogger(__name__)


class UserService(IUserService):
    """
    User service implementation with hybrid dependency approach.
    Repositories injected via method parameters, not constructor.
    """
    
    async def get_user_by_id(self, user_id: int, user_repo: IUserRepository) -> Optional[User]:
        """Get user by ID"""
        logger.debug(f"Getting user by ID: {user_id}")
        
        if user_id <= 0:
            raise ValidationException("Invalid user ID")
        
        user = await user_repo.get_by_id(user_id)
        
        if user:
            logger.info(f"User found: {user_id}")
        else:
            logger.warning(f"User not found: {user_id}")
            
        return user
    
    async def get_user_by_email(self, email: str, user_repo: IUserRepository) -> Optional[User]:
        """Get user by email"""
        logger.debug(f"Getting user by email: {email}")
        
        if not email or not email.strip():
            raise ValidationException("Email is required")
        
        # Basic email validation
        email = email.lower().strip()
        if '@' not in email or '.' not in email:
            raise ValidationException("Invalid email format")
        
        user = await user_repo.get_by_email(email)
        
        if user:
            logger.info(f"User found by email: {email}")
        else:
            logger.warning(f"User not found by email: {email}")
            
        return user
    
    async def create_user(self, user_data: UserCreate, user_repo: IUserRepository) -> User:
        """Create new user"""
        logger.info(f"Creating user: {user_data.email}")
        
        # Validate user data
        self._validate_user_data(user_data)
        
        # Check if user already exists
        existing_user = await user_repo.get_by_email(user_data.email.lower().strip())
        if existing_user:
            raise ConflictException(
                message="User with this email already exists",
                conflicting_field="email",
                conflicting_value=user_data.email
            )
        
        # Prepare user data for creation
        user_dict = {
            "email": user_data.email.lower().strip(),
            "full_name": user_data.full_name.strip() if user_data.full_name else None,
            "hashed_password": hash_password(user_data.password),
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        # Create user
        user = await user_repo.create(user_dict)
        
        logger.info(f"User created successfully: {user.email}")
        return user
    
    async def update_user(self, user_id: int, update_data: UserUpdate, user_repo: IUserRepository) -> User:
        """Update user"""
        logger.info(f"Updating user: {user_id}")
        
        # Check if user exists
        existing_user = await user_repo.get_by_id(user_id)
        if not existing_user:
            raise NotFoundException(
                message="User not found",
                resource_type="user",
                resource_id=str(user_id)
            )
        
        # Prepare update data
        update_dict = {}
        
        if update_data.email:
            email = update_data.email.lower().strip()
            if email != existing_user.email:
                # Check if new email is already taken
                email_user = await user_repo.get_by_email(email)
                if email_user and email_user.id != user_id:
                    raise ConflictException(
                        message="Email already in use",
                        conflicting_field="email",
                        conflicting_value=email
                    )
                update_dict["email"] = email
        
        if update_data.full_name is not None:
            update_dict["full_name"] = update_data.full_name.strip() if update_data.full_name else None
        
        if update_dict:
            update_dict["updated_at"] = datetime.utcnow()
            updated_user = await user_repo.update(user_id, update_dict)
            
            if updated_user:
                logger.info(f"User updated successfully: {user_id}")
                return updated_user
            else:
                raise NotFoundException("Failed to update user")
        
        # No changes to make
        return existing_user
    
    async def delete_user(self, user_id: int, user_repo: IUserRepository) -> bool:
        """Delete (deactivate) user"""
        logger.info(f"Deleting user: {user_id}")
        
        # Check if user exists
        existing_user = await user_repo.get_by_id(user_id)
        if not existing_user:
            raise NotFoundException(
                message="User not found",
                resource_type="user",
                resource_id=str(user_id)
            )
        
        # For soft delete, just deactivate the user
        success = await user_repo.update(user_id, {
            "is_active": False,
            "updated_at": datetime.utcnow()
        })
        
        if success:
            logger.info(f"User deactivated successfully: {user_id}")
            return True
        
        return False
    
    async def get_users(self, skip: int = 0, limit: int = 100, user_repo: IUserRepository = None) -> List[User]:
        """Get paginated list of users"""
        logger.debug(f"Getting users list: skip={skip}, limit={limit}")
        
        if skip < 0:
            skip = 0
        if limit <= 0 or limit > 1000:
            limit = 100
        
        users = await user_repo.get_all(skip, limit)
        
        logger.info(f"Retrieved {len(users)} users")
        return users
    
    def _validate_user_data(self, user_data: UserCreate) -> None:
        """Validate user creation data"""
        if not user_data.email or not user_data.email.strip():
            raise ValidationException("Email is required")
        
        if not user_data.password or len(user_data.password) < 8:
            raise ValidationException("Password must be at least 8 characters long")
        
        # Email format validation
        email = user_data.email.strip()
        if '@' not in email or '.' not in email:
            raise ValidationException("Invalid email format")
        
        # Password strength validation
        if len(user_data.password) > 100:
            raise ValidationException("Password cannot exceed 100 characters")
    
    async def get_user_by_id(self, user_id: int, user_repo: IUserRepository) -> Optional[User]:
        """
        Get user by ID with business logic validation.
        
        Args:
            user_id: The user's unique identifier
            user_repo: Repository instance for data access
            
        Returns:
            User model if found and accessible
        """
        logger.debug(f"Getting user by ID: {user_id}")
        
        if user_id <= 0:
            raise ValidationException("Invalid user ID")
        
        user = await user_repo.get_by_id(user_id)
        
        if user:
            logger.info(f"User found: {user_id}")
        else:
            logger.warning(f"User not found: {user_id}")
            
        return user
    
    async def get_user_by_email(self, email: str, user_repo: IUserRepository) -> Optional[User]:
        """
        Get user by email with business logic validation.
        
        Args:
            email: The user's email address
            user_repo: Repository instance for data access
            
        Returns:
            User model if found and accessible
        """
        logger.debug(f"Getting user by email: {email}")
        
        if not email or not email.strip():
            raise ValidationException("Email is required")
        
        # Basic email validation
        email = email.lower().strip()
        if '@' not in email or '.' not in email:
            raise ValidationException("Invalid email format")
        
        user = await user_repo.get_by_email(email)
        
        if user:
            logger.info(f"User found by email: {email}")
        else:
            logger.warning(f"User not found by email: {email}")
            
        return user
    
    async def create_user(self, user_data: UserCreate, user_repo: IUserRepository) -> User:
        """
        Create new user with business logic validation.
        
        Args:
            user_data: User creation data
            user_repo: Repository instance for data access
            
        Returns:
            Created user model
        """
        logger.info(f"Creating user: {user_data.email}")
        
        # Validate user data
        self._validate_user_data(user_data)
        
        # Check if user already exists
        existing_user = await user_repo.get_by_email(user_data.email.lower().strip())
        if existing_user:
            raise ConflictException(
                message="User with this email already exists",
                conflicting_field="email",
                conflicting_value=user_data.email
            )
        
        # Prepare user data for creation
        user_dict = {
            "email": user_data.email.lower().strip(),
            "full_name": user_data.full_name.strip() if user_data.full_name else None,
            "hashed_password": hash_password(user_data.password),
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        # Create user
        user = await user_repo.create(user_dict)
        
        logger.info(f"User created successfully: {user.email}")
        return user
    
    async def update_user(self, user_id: int, update_data: UserUpdate, user_repo: IUserRepository) -> User:
        """
        Update user with business logic validation.
        
        Args:
            user_id: The user's unique identifier
            update_data: User update data
            
        Returns:
            Updated user model
            
        Raises:
            NotFoundException: If user not found
            ValidationException: If update data is invalid
        """
        if user_id <= 0:
            raise ValidationException("Invalid user ID")
        
        # Get existing user to ensure it exists
        existing_user = await self.get_user_by_id(user_id)
        
        # Prepare update dictionary with only provided fields
        update_dict = {}
        
        # Validate and add email if provided
        if update_data.email is not None:
            try:
                validated_email = validate_email(update_data.email.strip())
                update_dict["email"] = validated_email.email
            except EmailNotValidError as e:
                raise ValidationException(f"Invalid email format: {str(e)}")
        
        # Add other fields if provided
        if update_data.full_name is not None:
            update_dict["full_name"] = update_data.full_name.strip()
        
        if update_data.profile_picture is not None:
            update_dict["profile_picture"] = update_data.profile_picture
        
        if hasattr(update_data, 'is_active') and update_data.is_active is not None:
            update_dict["is_active"] = update_data.is_active
        
        if not update_dict:
            raise ValidationException("No valid fields provided for update")
        
        logger.info(f"Updating user: {user_id}")
        updated_user = await self.user_repository.update(user_id, update_dict)
        
        if not updated_user:
            raise NotFoundException(
                message="User not found during update",
                resource_type="User", 
                resource_id=str(user_id)
            )
        
        return updated_user
    
    async def delete_user(self, user_id: int) -> bool:
        """
        Delete user with business logic validation.
        
        Args:
            user_id: The user's unique identifier
            
        Returns:
            True if deleted successfully
            
        Raises:
            NotFoundException: If user not found
            ValidationException: If user_id is invalid
        """
        if user_id <= 0:
            raise ValidationException("Invalid user ID")
        
        # Ensure user exists before attempting deletion
        await self.get_user_by_id(user_id)
        
        logger.info(f"Deleting user: {user_id}")
        success = await self.user_repository.delete(user_id)
        
        if not success:
            raise NotFoundException(
                message="User not found during deletion",
                resource_type="User",
                resource_id=str(user_id)
            )
        
        return success
    
    async def get_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        """
        Get paginated list of users with business logic filtering.
        
        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of accessible user models
            
        Raises:
            ValidationException: If pagination parameters are invalid
        """
        if skip < 0:
            raise ValidationException("Skip parameter cannot be negative")
        
        if limit <= 0 or limit > 1000:
            raise ValidationException("Limit must be between 1 and 1000")
        
        logger.debug(f"Getting users list: skip={skip}, limit={limit}")
        return await self.user_repository.get_all(skip, limit)
    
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
        # For example: require uppercase, lowercase, numbers, special chars