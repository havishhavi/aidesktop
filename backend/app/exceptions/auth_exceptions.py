"""
Authentication-related exceptions
"""

class AuthException(Exception):
    """Base authentication exception"""
    pass

class InvalidCredentialsException(AuthException):
    """Exception raised when credentials are invalid"""
    pass

class UserAlreadyExistsException(AuthException):
    """Exception raised when trying to create a user that already exists"""
    pass

class UserNotFoundException(AuthException):
    """Exception raised when user is not found"""
    pass

class PermissionDeniedException(AuthException):
    """Exception raised when user lacks required permissions"""
    pass

class InactiveUserException(AuthException):
    """Exception raised when user account is inactive"""
    pass

class UnverifiedUserException(AuthException):
    """Exception raised when user account is not verified"""
    pass

class TokenExpiredException(AuthException):
    """Exception raised when JWT token is expired"""
    pass

class InvalidTokenException(AuthException):
    """Exception raised when JWT token is invalid"""
    pass