"""
Authentication-related Pydantic schemas for request/response validation.
These schemas align with the hybrid dependency architecture.
"""

from pydantic import BaseModel, EmailStr, validator
from typing import Optional, Dict, Any
from datetime import datetime


class UserRegistration(BaseModel):
    """Schema for user registration requests."""
    email: EmailStr
    username: str
    password: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    
    @validator('password')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if not any(char.isdigit() for char in v):
            raise ValueError('Password must contain at least one digit')
        if not any(char.isupper() for char in v):
            raise ValueError('Password must contain at least one uppercase letter')
        return v
    
    @validator('username')
    def validate_username(cls, v):
        if len(v) < 3:
            raise ValueError('Username must be at least 3 characters long')
        if not v.isalnum():
            raise ValueError('Username must contain only alphanumeric characters')
        return v
    
    @validator('email')
    def validate_email(cls, v):
        if v:
            return v.lower().strip()
        return v


class UserLogin(BaseModel):
    """Schema for user login requests."""
    email: EmailStr
    password: str
    
    @validator('email')
    def normalize_email(cls, v):
        if v:
            return v.lower().strip()
        return v


class UserInfo(BaseModel):
    """Schema for user information in authentication responses."""
    id: int
    email: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    full_name: Optional[str] = None  # Computed property
    profile_picture: Optional[str] = None
    is_active: bool
    created_at: Optional[datetime] = None
    last_login: Optional[datetime] = None
    sso_provider: Optional[str] = None
    
    class Config:
        from_attributes = True


class AuthResponse(BaseModel):
    """Schema for authentication responses (login/register/sso)."""
    user: UserInfo
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    
    class Config:
        from_attributes = True


class TokenRefreshRequest(BaseModel):
    """Schema for token refresh requests."""
    refresh_token: str


class TokenRefreshResponse(BaseModel):
    """Schema for token refresh responses."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class PasswordChangeRequest(BaseModel):
    """Schema for password change requests."""
    old_password: str
    new_password: str
    
    @validator('new_password')
    def validate_new_password(cls, v):
        if not v or len(v) < 8:
            raise ValueError('New password must be at least 8 characters long')
        if len(v) > 100:
            raise ValueError('New password cannot exceed 100 characters')
        return v


class SSOAuthRequest(BaseModel):
    """Schema for SSO authentication requests."""
    email: EmailStr
    sso_provider: str
    sso_id: str
    full_name: Optional[str] = None
    profile_picture: Optional[str] = None
    
    @validator('sso_provider')
    def validate_sso_provider(cls, v):
        allowed_providers = ['google', 'github', 'microsoft', 'facebook']
        if v.lower() not in allowed_providers:
            raise ValueError(f'SSO provider must be one of: {", ".join(allowed_providers)}')
        return v.lower()
    
    @validator('email')
    def normalize_email(cls, v):
        if v:
            return v.lower().strip()
        return v


class TokenVerificationResponse(BaseModel):
    """Schema for token verification responses."""
    user_id: int
    email: str
    is_active: bool


class LogoutResponse(BaseModel):
    """Schema for logout responses."""
    message: str = "Successfully logged out"
    success: bool = True


class PasswordChangeResponse(BaseModel):
    """Schema for password change responses."""
    message: str = "Password changed successfully"
    success: bool = True