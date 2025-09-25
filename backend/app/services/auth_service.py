import logging
from datetime import datetime
from typing import Optional

from app.repositories.interfaces.user_repository import IUserRepository
from app.schemas.user import AuthResponse, UserResponse
from app.auth.password_utils import hash_password, verify_password
from app.auth.jwt_handler import create_access_token
from app.exceptions.auth_exceptions import InvalidCredentialsException, UserAlreadyExistsException
from app.models.user import UserType

logger = logging.getLogger(__name__)

class AuthService:
    """Authentication service with admin/user portal separation"""
    
    async def register_user(self, user_data, user_repo: IUserRepository) -> AuthResponse:
        """Register a new regular user"""
        logger.info(f"Registering user: {user_data.email}")
        
        # Check if user already exists
        existing_user = await user_repo.get_by_email(user_data.email)
        if existing_user:
            raise UserAlreadyExistsException(f"User with email {user_data.email} already exists")
        
        # Check username uniqueness
        existing_username = await user_repo.get_by_username(user_data.username)
        if existing_username:
            raise UserAlreadyExistsException(f"Username {user_data.username} already exists")
        
        # Hash password
        hashed_password = hash_password(user_data.password)
        
        # Create user data
        user_dict = {
            "email": user_data.email,
            "username": user_data.username,
            "first_name": getattr(user_data, 'first_name', ''),
            "last_name": getattr(user_data, 'last_name', ''),
            "password_hash": hashed_password,
            "is_active": True,
            "is_verified": False,
            "user_type": UserType.USER  # Default to regular user
        }
        
        user = await user_repo.create(user_dict)
        logger.info(f"User registered successfully: {user.email}")
        
        # Create access token
        access_token = create_access_token(data={
            "sub": str(user.id), 
            "type": user.user_type.value,
            "email": user.email
        })
        
        return AuthResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse.from_orm(user)
        )
    
    async def authenticate_user(self, email: str, password: str, user_repo: IUserRepository, login_type: str = "user") -> AuthResponse:
        """Authenticate user with portal type validation"""
        logger.info(f"Authenticating user: {email} for {login_type} portal")
        
        # Find user
        user = await user_repo.get_by_email(email)
        if not user:
            logger.warning(f"User not found: {email}")
            raise InvalidCredentialsException("Invalid email or password")
        
        # Check if SSO user trying password login
        if user.is_sso_user:
            logger.warning(f"SSO user trying password login: {email}")
            raise InvalidCredentialsException("Please use Google Sign-In for this account")
        
        # Verify password
        if not user.password_hash or not verify_password(password, user.password_hash):
            logger.warning(f"Invalid password for user: {email}")
            raise InvalidCredentialsException("Invalid email or password")
        
        # Check if account is active
        if not user.is_active:
            logger.warning(f"Inactive user login attempt: {email}")
            raise InvalidCredentialsException("User account is inactive")
        
        # Portal-specific validation
        if login_type == "admin":
            if not user.is_admin():
                logger.warning(f"Non-admin user trying admin portal: {email}")
                raise InvalidCredentialsException("Admin access required. Please use the regular user login.")
        elif login_type == "user":
            if user.is_admin():
                logger.warning(f"Admin user trying user portal: {email}")
                raise InvalidCredentialsException("Please use the admin login portal for administrative access.")
        
        logger.info(f"User authenticated successfully: {email} as {user.user_type.value}")
        
        # Create access token with user type
        access_token = create_access_token(data={
            "sub": str(user.id), 
            "type": user.user_type.value,
            "email": user.email,
            "login_portal": login_type
        })
        
        return AuthResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse.from_orm(user)
        )
    
    async def create_admin_user(self, email: str, password: str, first_name: str, last_name: str, user_repo: IUserRepository) -> AuthResponse:
        """Create admin user (system setup)"""
        logger.info(f"Creating admin user: {email}")
        
        # Check if user already exists
        existing_user = await user_repo.get_by_email(email)
        if existing_user:
            logger.warning(f"Admin user already exists: {email}")
            raise UserAlreadyExistsException(f"User with email {email} already exists")
        
        # Hash password
        hashed_password = hash_password(password)
        
        # Generate username
        username = email.split('@')[0] + "_admin"
        
        # Check username uniqueness and modify if needed
        counter = 1
        base_username = username
        while await user_repo.get_by_username(username):
            username = f"{base_username}_{counter}"
            counter += 1
        
        # Create admin user
        user_dict = {
            "email": email,
            "username": username,
            "first_name": first_name,
            "last_name": last_name,
            "password_hash": hashed_password,
            "is_active": True,
            "is_verified": True,
            "user_type": UserType.ADMIN
        }
        
        user = await user_repo.create(user_dict)
        logger.info(f"Admin user created successfully: {email}")
        
        # Create access token
        access_token = create_access_token(data={
            "sub": str(user.id), 
            "type": "admin",
            "email": user.email,
            "login_portal": "admin"
        })
        
        return AuthResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse.from_orm(user)
        )
    
    async def authenticate_sso_user(self, sso_data: dict, user_repo: IUserRepository) -> AuthResponse:
        """Authenticate or register SSO user (always regular user)"""
        logger.info(f"SSO authentication for: {sso_data['email']}")
        
        user = await user_repo.get_by_email(sso_data["email"])
        
        if not user:
            # Create new SSO user
            username_base = sso_data["email"].split("@")[0]
            username = username_base + str(hash(sso_data["email"]))[:6]
            
            # Ensure unique username
            counter = 1
            base_username = username
            while await user_repo.get_by_username(username):
                username = f"{base_username}_{counter}"
                counter += 1
            
            user_dict = {
                "email": sso_data["email"],
                "username": username,
                "first_name": sso_data.get("first_name", ""),
                "last_name": sso_data.get("last_name", ""),
                "is_active": True,
                "is_verified": True,
                "is_sso_user": True,
                "user_type": UserType.USER  # SSO users are always regular users
            }
            user = await user_repo.create(user_dict)
            logger.info(f"Created new SSO user: {user.id}")
        else:
            # Update existing user's SSO status if needed
            if not user.is_sso_user:
                await user_repo.update(user.id, {"is_sso_user": True})
                user = await user_repo.get_by_id(user.id)
            logger.info(f"Updated existing SSO user: {user.id}")
        
        # Create access token
        access_token = create_access_token(data={
            "sub": str(user.id), 
            "type": user.user_type.value,
            "email": user.email,
            "login_portal": "user",
            "sso": True
        })
        
        return AuthResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse.from_orm(user)
        )
    
    async def verify_user_permissions(self, user_id: int, permission: str, user_repo: IUserRepository) -> bool:
        """Verify if user has specific permission"""
        user = await user_repo.get_by_id(user_id)
        if not user or not user.is_active:
            return False
        
        return user.has_permission(permission)
    
    async def get_user_info(self, user_id: int, user_repo: IUserRepository) -> Optional[UserResponse]:
        """Get user information"""
        user = await user_repo.get_by_id(user_id)
        if not user:
            return None
        
        return UserResponse.from_orm(user)