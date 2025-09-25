"""
Base exceptions for the aidesktop application.
All custom exceptions inherit from AppException for proper error hierarchy.
"""

from typing import Optional, Dict, Any


class AppException(Exception):
    """
    Base exception for all application errors.
    Provides structured error information for consistent error handling.
    """
    def __init__(
        self, 
        message: str, 
        error_code: Optional[str] = None,
        status_code: int = 500,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.status_code = status_code
        self.details = details or {}


class ValidationException(AppException):
    """Exception raised when validation fails."""
    
    def __init__(
        self, 
        message: str = "Validation failed", 
        field_errors: Optional[Dict[str, str]] = None,
        error_code: str = "VALIDATION_ERROR"
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            status_code=400,
            details={"field_errors": field_errors or {}}
        )
        self.field_errors = field_errors or {}


class AuthenticationException(AppException):
    """Exception raised when authentication fails."""
    
    def __init__(
        self, 
        message: str = "Authentication failed", 
        error_code: str = "AUTHENTICATION_ERROR"
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            status_code=401
        )


class AuthorizationException(AppException):
    """Exception raised when authorization/permissions fail."""
    
    def __init__(
        self, 
        message: str = "Access denied", 
        error_code: str = "AUTHORIZATION_ERROR",
        required_permissions: Optional[list] = None
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            status_code=403,
            details={"required_permissions": required_permissions or []}
        )
        self.required_permissions = required_permissions or []


class NotFoundException(AppException):
    """Exception raised when a resource is not found."""
    
    def __init__(
        self, 
        message: str = "Resource not found", 
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        error_code: str = "NOT_FOUND_ERROR"
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            status_code=404,
            details={"resource_type": resource_type, "resource_id": resource_id}
        )
        self.resource_type = resource_type
        self.resource_id = resource_id


class ConflictException(AppException):
    """Exception raised when there's a conflict with existing data."""
    
    def __init__(
        self, 
        message: str = "Resource conflict", 
        conflicting_field: Optional[str] = None,
        conflicting_value: Optional[str] = None,
        error_code: str = "CONFLICT_ERROR"
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            status_code=409,
            details={
                "conflicting_field": conflicting_field, 
                "conflicting_value": conflicting_value
            }
        )
        self.conflicting_field = conflicting_field
        self.conflicting_value = conflicting_value


class DatabaseException(AppException):
    """Exception raised when database operations fail."""
    
    def __init__(
        self, 
        message: str = "Database operation failed", 
        operation: Optional[str] = None,
        error_code: str = "DATABASE_ERROR"
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            status_code=500,
            details={"operation": operation}
        )
        self.operation = operation


class ExternalServiceException(AppException):
    """Exception raised when external service calls fail."""
    
    def __init__(
        self, 
        message: str = "External service error", 
        service_name: Optional[str] = None,
        error_code: str = "EXTERNAL_SERVICE_ERROR"
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            status_code=502,
            details={"service_name": service_name}
        )
        self.service_name = service_name