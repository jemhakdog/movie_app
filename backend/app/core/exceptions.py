from fastapi import FastAPI, Request, status, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from typing import Optional
from app.config import settings

class AuthException(HTTPException):
    """Custom authentication exception"""
    def __init__(self, status_code: int, detail: str, headers: Optional[dict] = None):
        super().__init__(status_code=status_code, detail=detail, headers=headers)

class TMDBException(HTTPException):
    """Custom TMDB API exception"""
    def __init__(self, detail: str, status_code: int = 500, headers: Optional[dict] = None):
        super().__init__(status_code=status_code, detail=detail, headers=headers)

def setup_exception_handlers(app: FastAPI):
    """Configure exception handlers for the FastAPI application"""

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        # Convert error details to strings to handle bytes and other non-serializable types
        errors = []
        for error in exc.errors():
            error_dict = {}
            for key, value in error.items():
                if isinstance(value, bytes):
                    error_dict[key] = value.decode('utf-8', errors='replace')
                else:
                    error_dict[key] = str(value)
            errors.append(error_dict)
    
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"detail": errors, "message": "Validation Error"},
        )

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        if settings.DEBUG:
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={"detail": str(exc), "message": "Internal Server Error"},
            )
        else:
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={"message": "Internal Server Error"},
            )

    print("Exception handlers configured successfully")