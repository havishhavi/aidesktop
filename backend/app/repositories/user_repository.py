"""
User Repository implementation with admin functionality
"""
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func, or_, and_

from app.models.user import User, UserType
from app.repositories.interfaces.user_repository import IUserRepository

logger = logging.getLogger(__name__)

class UserRepository(IUserRepository):
    """User repository with admin management functionality"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def create(self, user_data: Dict[str, Any]) -> User:
        """Create a new user"""
        try:
            # Convert user_type string to enum if needed
            if 'user_type' in user_data and isinstance(user_data['user_type'], str):
                user_data['user_type'] = UserType(user_data['user_type'])
            
            user = User(**user_data)
            self.db.add(user)
            self.db.commit()
            self.db.refresh(user)
            
            logger.info(f"User created: {user.id} - {user.email}")
            return user
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating user: {str(e)}")
            raise
    
    async def get_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID"""
        try:
            user = self.db.query(User).filter(User.id == user_id).first()
            return user
        except Exception as e:
            logger.error(f"Error getting user by ID {user_id}: {str(e)}")
            raise
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        try:
            user = self.db.query(User).filter(User.email == email).first()
            return user
        except Exception as e:
            logger.error(f"Error getting user by email {email}: {str(e)}")
            raise
    
    async def get_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        try:
            user = self.db.query(User).filter(User.username == username).first()
            return user
        except Exception as e:
            logger.error(f"Error getting user by username {username}: {str(e)}")
            raise
    
    async def update(self, user_id: int, update_data: Dict[str, Any]) -> User:
        """Update user"""
        try:
            user = await self.get_by_id(user_id)
            if not user:
                raise ValueError(f"User with ID {user_id} not found")
            
            # Convert user_type string to enum if needed
            if 'user_type' in update_data and isinstance(update_data['user_type'], str):
                update_data['user_type'] = UserType(update_data['user_type'])
            
            for field, value in update_data.items():
                if hasattr(user, field):
                    setattr(user, field, value)
            
            user.updated_at = func.now()
            self.db.commit()
            self.db.refresh(user)
            
            logger.info(f"User updated: {user.id} - {user.email}")
            return user
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating user {user_id}: {str(e)}")
            raise
    
    async def delete(self, user_id: int) -> bool:
        """Delete user (hard delete)"""
        try:
            user = await self.get_by_id(user_id)
            if not user:
                return False
            
            self.db.delete(user)
            self.db.commit()
            
            logger.info(f"User deleted: {user_id}")
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting user {user_id}: {str(e)}")
            raise
    
    # Admin-specific methods
    async def get_all_users_with_filters(
        self, 
        skip: int = 0, 
        limit: int = 100, 
        filters: Optional[Dict[str, Any]] = None
    ) -> List[User]:
        """Get all users with pagination and filtering"""
        try:
            query = self.db.query(User)
            
            if filters:
                # User type filter
                if 'user_type' in filters:
                    if filters['user_type'] == 'admin':
                        query = query.filter(User.user_type == UserType.ADMIN)
                    elif filters['user_type'] == 'user':
                        query = query.filter(User.user_type == UserType.USER)
                
                # Active status filter
                if 'is_active' in filters:
                    query = query.filter(User.is_active == filters['is_active'])
                
                # Search filter (email, username, or name)
                if 'search' in filters and filters['search']:
                    search_term = f"%{filters['search']}%"
                    query = query.filter(
                        or_(
                            User.email.ilike(search_term),
                            User.username.ilike(search_term),
                            User.first_name.ilike(search_term),
                            User.last_name.ilike(search_term)
                        )
                    )
            
            # Order by created_at descending
            query = query.order_by(User.created_at.desc())
            
            # Apply pagination
            users = query.offset(skip).limit(limit).all()
            
            return users
            
        except Exception as e:
            logger.error(f"Error getting users with filters: {str(e)}")
            raise
    
    async def get_users_by_type(self, user_type: str) -> List[User]:
        """Get users by type (admin/user)"""
        try:
            if user_type == 'admin':
                users = self.db.query(User).filter(User.user_type == UserType.ADMIN).all()
            elif user_type == 'user':
                users = self.db.query(User).filter(User.user_type == UserType.USER).all()
            else:
                users = []
            
            return users
            
        except Exception as e:
            logger.error(f"Error getting users by type {user_type}: {str(e)}")
            raise
    
    async def count_users(self, filters: Optional[Dict[str, Any]] = None) -> int:
        """Count users with optional filters"""
        try:
            query = self.db.query(User)
            
            if filters:
                if 'is_active' in filters:
                    query = query.filter(User.is_active == filters['is_active'])
                
                if 'user_type' in filters:
                    if filters['user_type'] == 'admin':
                        query = query.filter(User.user_type == UserType.ADMIN)
                    elif filters['user_type'] == 'user':
                        query = query.filter(User.user_type == UserType.USER)
                
                if 'is_sso_user' in filters:
                    query = query.filter(User.is_sso_user == filters['is_sso_user'])
                
                if 'is_verified' in filters:
                    query = query.filter(User.is_verified == filters['is_verified'])
            
            count = query.count()
            return count
            
        except Exception as e:
            logger.error(f"Error counting users: {str(e)}")
            raise
    
    async def get_recent_users(self, days: int = 30) -> List[User]:
        """Get users registered in the last N days"""
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            users = self.db.query(User).filter(
                User.created_at >= cutoff_date
            ).order_by(User.created_at.desc()).all()
            
            return users
            
        except Exception as e:
            logger.error(f"Error getting recent users: {str(e)}")
            raise
    
    async def get_active_users(self) -> List[User]:
        """Get all active users"""
        try:
            users = self.db.query(User).filter(User.is_active == True).all()
            return users
        except Exception as e:
            logger.error(f"Error getting active users: {str(e)}")
            raise
    
    async def get_admin_users(self) -> List[User]:
        """Get all admin users"""
        try:
            users = self.db.query(User).filter(User.user_type == UserType.ADMIN).all()
            return users
        except Exception as e:
            logger.error(f"Error getting admin users: {str(e)}")
            raise
    
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Get all users with pagination"""
        try:
            users = self.db.query(User).offset(skip).limit(limit).all()
            return users
        except Exception as e:
            logger.error(f"Error getting all users: {str(e)}")
            raise
    
    async def count(self, filters: Optional[Dict[str, Any]] = None) -> int:
        """Count users with filters"""
        return await self.count_users(filters)
    
    async def get_admin_stats(self) -> Dict[str, int]:
        """Get statistics for admin dashboard"""
        try:
            total_users = self.db.query(func.count(User.id)).scalar()
            active_users = self.db.query(func.count(User.id)).filter(User.is_active == True).scalar()
            admin_users = self.db.query(func.count(User.id)).filter(User.user_type == UserType.ADMIN).scalar()
            regular_users = self.db.query(func.count(User.id)).filter(User.user_type == UserType.USER).scalar()
            sso_users = self.db.query(func.count(User.id)).filter(User.is_sso_user == True).scalar()
            
            # Recent registrations (last 7 days)
            seven_days_ago = datetime.now() - timedelta(days=7)
            recent_registrations = self.db.query(func.count(User.id)).filter(
                User.created_at >= seven_days_ago
            ).scalar()
            
            return {
                "total_users": total_users,
                "active_users": active_users,
                "admin_users": admin_users,
                "regular_users": regular_users,
                "sso_users": sso_users,
                "recent_registrations": recent_registrations
            }
        except Exception as e:
            logger.error(f"Error getting admin stats: {str(e)}")
            raise