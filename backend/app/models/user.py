from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum
from sqlalchemy.sql import func
from app.database import Base
import enum

class UserType(enum.Enum):
    ADMIN = "admin"
    USER = "user"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=True)  # Nullable for SSO users
    first_name = Column(String(100))
    last_name = Column(String(100))
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    is_sso_user = Column(Boolean, default=False)
    
    # Simple user type field
    user_type = Column(Enum(UserType), default=UserType.USER)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    @property
    def full_name(self):
        """Computed property for full name"""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        elif self.first_name:
            return self.first_name
        elif self.last_name:
            return self.last_name
        return "Not provided"
    
    def is_admin(self) -> bool:
        """Check if user is admin"""
        return self.user_type == UserType.ADMIN
    
    def is_user(self) -> bool:
        """Check if user is regular user"""
        return self.user_type == UserType.USER
    
    def get_permissions(self) -> list:
        """Get permissions based on user type"""
        if self.is_admin():
            return [
                'users:create', 'users:read', 'users:update', 'users:delete',
                'settings:read', 'settings:update',
                'profile:read', 'profile:update',
                'admin:access'  # Special permission for admin portal
            ]
        else:
            return [
                'profile:read', 'profile:update'
            ]
    
    def has_permission(self, permission: str) -> bool:
        """Check if user has specific permission"""
        user_permissions = self.get_permissions()
        return permission in user_permissions
    
    def __repr__(self):
        return f"<User(id={self.id}, email='{self.email}', type='{self.user_type.value}')>"