"""
User Repository Interface
"""
from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any
from app.models.user import User

class IUserRepository(ABC):
    """User repository interface"""
    
    @abstractmethod
    async def create(self, user_data: Dict[str, Any]) -> User:
        """Create a new user"""
        pass
    
    @abstractmethod
    async def get_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID"""
        pass
    
    @abstractmethod
    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        pass
    
    @abstractmethod
    async def get_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        pass
    
    @abstractmethod
    async def update(self, user_id: int, update_data: Dict[str, Any]) -> User:
        """Update user"""
        pass
    
    @abstractmethod
    async def delete(self, user_id: int) -> bool:
        """Delete user"""
        pass
    
    @abstractmethod
    async def get_all_users_with_filters(
        self, 
        skip: int = 0, 
        limit: int = 100, 
        filters: Optional[Dict[str, Any]] = None
    ) -> List[User]:
        """Get all users with pagination and filtering"""
        pass
    
    @abstractmethod
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Get all users"""
        pass
    
    @abstractmethod
    async def count(self, filters: Optional[Dict[str, Any]] = None) -> int:
        """Count users with filters"""
        pass
    
    @abstractmethod
    async def get_admin_stats(self) -> Dict[str, int]:
        """Get statistics for admin dashboard"""
        pass
    
    @abstractmethod
    async def get_users_by_type(self, user_type: str) -> List[User]:
        """Get users by type"""
        pass
    
    @abstractmethod
    async def count_users(self, filters: Optional[Dict[str, Any]] = None) -> int:
        """Count users with optional filters"""
        pass
    
    @abstractmethod
    async def get_recent_users(self, days: int = 30) -> List[User]:
        """Get users registered in the last N days"""
        pass