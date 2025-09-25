"""
Exception module for aidesktop application.
Contains custom exceptions for proper error handling.
"""

from .base import (
    AppException,
    ValidationException,
    AuthenticationException,
    AuthorizationException,
    ConflictException,
    NotFoundException,
    DatabaseException,
    ExternalServiceException
)

__all__ = [
    "AppException",
    "ValidationException",
    "AuthenticationException",
    "AuthorizationException",
    "ConflictException",
    "NotFoundException",
    "DatabaseException", 
    "ExternalServiceException"
]