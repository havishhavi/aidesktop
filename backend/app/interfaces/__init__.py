"""
Interface definitions for aidesktop application.
Defines contracts that implementations must follow for Dependency Inversion Principle.
"""

from .repository import IUserRepository
from .service import IUserService, IAuthService

__all__ = [
    "IUserRepository",
    "IUserService", 
    "IAuthService"
]