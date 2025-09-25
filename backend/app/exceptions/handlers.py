"""
Exception handlers for FastAPI application.
Provides consistent error responses across the application.
"""

from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError
import logging

from .base import AppException, DatabaseException


logger = logging.getLogger(__name__)


async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    """
    Handler for custom application exceptions.
    Returns structured error response with proper HTTP status codes.
    """
    logger.error(f"AppException: {exc.message} - Code: {exc.error_code}")
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": True,
            "message": exc.message,
            "error_code": exc.error_code,
            "details": exc.details
        }
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """
    Handler for FastAPI validation errors.
    Converts validation errors to consistent format.
    """
    logger.warning(f"Validation error: {exc.errors()}")
    
    field_errors = {}
    for error in exc.errors():
        field = ".".join(str(x) for x in error["loc"][1:])  # Skip 'body' prefix
        field_errors[field] = error["msg"]
    
    return JSONResponse(
        status_code=400,
        content={
            "error": True,
            "message": "Validation failed",
            "error_code": "VALIDATION_ERROR",
            "details": {
                "field_errors": field_errors
            }
        }
    )


async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError) -> JSONResponse:
    """
    Handler for SQLAlchemy database errors.
    Converts database errors to structured format.
    """
    logger.error(f"Database error: {str(exc)}")
    
    # Convert to our custom exception
    db_exc = DatabaseException(
        message="Database operation failed",
        operation=request.method
    )
    
    return JSONResponse(
        status_code=db_exc.status_code,
        content={
            "error": True,
            "message": db_exc.message,
            "error_code": db_exc.error_code,
            "details": db_exc.details
        }
    )


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """
    Handler for FastAPI HTTP exceptions.
    Maintains existing FastAPI error structure.
    """
    logger.warning(f"HTTP Exception: {exc.status_code} - {exc.detail}")
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": True,
            "message": exc.detail,
            "error_code": f"HTTP_{exc.status_code}",
            "details": {}
        }
    )


async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Handler for all other unhandled exceptions.
    Provides safe error response without exposing internal details.
    """
    logger.error(f"Unhandled exception: {type(exc).__name__}: {str(exc)}", exc_info=True)
    
    return JSONResponse(
        status_code=500,
        content={
            "error": True,
            "message": "Internal server error",
            "error_code": "INTERNAL_ERROR",
            "details": {}
        }
    )