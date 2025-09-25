"""
Admin authentication routes for separate admin portal
"""
import logging
from fastapi import APIRouter, Depends, HTTPException, status, Form
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService
from app.schemas.user import AuthResponse, AdminSetup
from app.middleware.admin_middleware import require_admin
from app.exceptions.auth_exceptions import InvalidCredentialsException, UserAlreadyExistsException

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/admin/auth", tags=["Admin Authentication"])

@router.post("/login", response_model=AuthResponse)
async def admin_login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """Admin login endpoint - separate from user login"""
    try:
        logger.info(f"Admin login attempt for: {form_data.username}")
        
        user_repo = UserRepository(db)
        auth_service = AuthService()
        
        result = await auth_service.authenticate_user(
            form_data.username,  # Can be email or username
            form_data.password, 
            user_repo,
            login_type="admin"  # Specify admin login
        )
        
        logger.info(f"Admin login successful for: {form_data.username}")
        return result
        
    except InvalidCredentialsException as e:
        logger.warning(f"Admin login failed for {form_data.username}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
        logger.error(f"Admin login error for {form_data.username}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Admin login failed"
        )

@router.post("/setup", response_model=AuthResponse)
async def setup_admin_user(
    admin_email: str = Form(..., description="Admin email address"),
    admin_password: str = Form(..., description="Admin password"),
    admin_first_name: str = Form(..., description="Admin first name"),
    admin_last_name: str = Form(..., description="Admin last name"),
    setup_key: str = Form(..., description="System setup key"),
    db: Session = Depends(get_db)
):
    """Create the first admin user (system setup only)"""
    try:
        # Simple setup key validation (in production, use environment variable)
        SETUP_KEY = "admin_setup_2025"  # This should be from environment
        if setup_key != SETUP_KEY:
            logger.warning(f"Invalid setup key attempt from {admin_email}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid setup key"
            )
        
        # Check if any admin users already exist
        user_repo = UserRepository(db)
        existing_admins = await user_repo.get_users_by_type("admin")
        
        if existing_admins:
            logger.warning(f"Admin setup attempted but admins already exist")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Admin users already exist. Use regular admin creation process."
            )
        
        logger.info(f"Setting up first admin user: {admin_email}")
        
        auth_service = AuthService()
        result = await auth_service.create_admin_user(
            admin_email,
            admin_password,
            admin_first_name,
            admin_last_name,
            user_repo
        )
        
        logger.info(f"First admin user created successfully: {admin_email}")
        return result
        
    except UserAlreadyExistsException as e:
        logger.warning(f"Admin setup failed - user exists: {admin_email}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Admin setup error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Admin setup failed"
        )

@router.post("/create-admin", response_model=AuthResponse)
async def create_additional_admin(
    admin_email: str = Form(..., description="New admin email address"),
    admin_password: str = Form(..., description="New admin password"),
    admin_first_name: str = Form(..., description="New admin first name"),
    admin_last_name: str = Form(..., description="New admin last name"),
    current_admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Create additional admin user (requires existing admin)"""
    try:
        logger.info(f"Admin {current_admin.email} creating new admin: {admin_email}")
        
        user_repo = UserRepository(db)
        auth_service = AuthService()
        
        result = await auth_service.create_admin_user(
            admin_email,
            admin_password,
            admin_first_name,
            admin_last_name,
            user_repo
        )
        
        logger.info(f"New admin user created by {current_admin.email}: {admin_email}")
        return result
        
    except UserAlreadyExistsException as e:
        logger.warning(f"Admin creation failed - user exists: {admin_email}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Admin creation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Admin creation failed"
        )

@router.get("/me")
async def get_admin_profile(
    current_admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Get current admin user profile"""
    try:
        return {
            "id": current_admin.id,
            "email": current_admin.email,
            "username": current_admin.username,
            "first_name": current_admin.first_name,
            "last_name": current_admin.last_name,
            "full_name": current_admin.full_name,
            "user_type": current_admin.user_type.value,
            "is_active": current_admin.is_active,
            "is_verified": current_admin.is_verified,
            "created_at": current_admin.created_at,
            "permissions": current_admin.get_permissions()
        }
    except Exception as e:
        logger.error(f"Error getting admin profile: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get admin profile"
        )

@router.post("/logout")
async def admin_logout(
    current_admin = Depends(require_admin)
):
    """Admin logout (token invalidation would be handled on frontend)"""
    try:
        logger.info(f"Admin logout: {current_admin.email}")
        return {"message": "Admin logged out successfully"}
    except Exception as e:
        logger.error(f"Admin logout error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Logout failed"
        )