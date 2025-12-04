from datetime import datetime, timedelta
from typing import Optional, Any
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError
from app.config import settings
from app.schemas.user import TokenData
from app.models.user import User
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from .exceptions import AuthException
from app.database import get_db

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# OAuth2 scheme for token handling
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login")

def setup_security(app):
    """Configure security middleware for the FastAPI application"""
    # CORS Configuration
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=settings.CORS_METHODS,
        allow_headers=settings.CORS_HEADERS,
    )

    # Add other security middleware as needed
    print("Security middleware configured successfully")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against a hashed password"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Hash a password for storing"""
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def create_refresh_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT refresh token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(days=7)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
) -> User:
    """Get the current user from JWT token"""
    credentials_exception = AuthException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username = payload.get("sub")
        print(payload)
        print("Username from token: ", username)
        print("Token payload: ", payload)
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=str(username))
        print("Token data: ", token_data)
    except (JWTError, ValidationError) as e:
        print("Error: ", e)
        raise credentials_exception

    # Get user from database
    try:
        result = await db.execute(select(User).where(User.username == token_data.username))
        user = result.scalar_one_or_none()
        if user is None:
            raise credentials_exception
        return user
    except Exception as e:
        print(f"Error getting user from database: {e}")
        raise credentials_exception from e

async def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    """Get current active user"""
    if not current_user.is_active:
        raise AuthException(
            status_code=status.HTTP_400_FORBIDDEN,
            detail="Inactive user",
        )
    return current_user

def get_token_expiration_time() -> timedelta:
    """Get token expiration time from settings"""
    return timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

def get_refresh_token_expiration_time() -> timedelta:
    """Get refresh token expiration time from settings"""
    return timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)

def verify_refresh_token(token: str) -> Optional[str]:
    """Verify a refresh token and return username if valid"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username = payload.get("sub")
        return username
    except JWTError:
        return None

async def get_user_from_token(username: str, db: AsyncSession) -> Optional[User]:
    """Get user from database by username"""
    try:
        result = await db.execute(select(User).where(User.username == username))
        user = result.scalar_one_or_none()
        return user
    except Exception:
        return None