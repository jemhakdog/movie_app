from fastapi import APIRouter, Depends, status, HTTPException, Request, Form
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.schemas.user import UserCreate, UserRead, UserUpdate, UserLogin, Token
from app.services.auth_service import AuthService
from app.core.security import get_current_active_user, get_current_user
from app.models.user import User
from typing import Optional
from app.services.cache_service import cache_response, RedisCacheService

router = APIRouter()

@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register_user(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
) -> UserRead:
    """
    Register a new user

    Args:
        user_data: User registration data
        db: Database session

    Returns:
        Created user data
    """
    return await AuthService.create_user(db, user_data)

@router.post("/login", response_model=Token)
async def login_user(
    request: Request,
    username: Optional[str] = Form(None),
    password: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db)
) -> Token:
    """
    Authenticate user and return JWT tokens

    Args:
        request: FastAPI request object
        username: Username from form data
        password: Password from form data
        db: Database session

    Returns:
        JWT tokens
    """
    # Handle both JSON and form data
    if username and password:
        # Form data
        login_username = username
        login_password = password
    else:
        # JSON data
        try:
            json_data = await request.json()
            login_username = json_data.get("username")
            login_password = json_data.get("password")
        except:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid request format. Expected JSON or form data with username and password."
            )

    if not login_username or not login_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username and password are required"
        )

    user = await AuthService.authenticate_user(db, login_username, login_password)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Update last login time
    await AuthService.update_last_login(db, user.id)

    # Create and return tokens
    tokens = AuthService.create_tokens(user)
    return Token(**tokens)

@router.get("/me", response_model=UserRead)
@cache_response(ttl=RedisCacheService.SHORT_TTL)  # 5 minutes
async def get_current_user_profile(
    request: Request,
    current_user: User = Depends(get_current_active_user)
) -> UserRead:
    """
    Get current user profile

    Args:
        current_user: Authenticated user

    Returns:
        Current user data
    """
    return UserRead.from_orm(current_user)

@router.put("/me", response_model=UserRead)
async def update_current_user_profile(
    request: Request,
    user_data: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> UserRead:
    """
    Update current user profile

    Args:
        user_data: User data to update
        current_user: Authenticated user
        db: Database session

    Returns:
        Updated user data
    """
    result = await AuthService.update_user(db, current_user.id, user_data, current_user)

    # Invalidate user's profile cache
    if request.app.state.cache_service:
        request.app.state.cache_service.invalidate_user_cache(str(current_user.id))

    return result

@router.put("/password", response_model=UserRead)
async def change_password(
    request: Request,
    password_data: dict,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> UserRead:
    """
    Change user password

    Args:
        password_data: Dictionary containing current_password and new_password
        current_user: Authenticated user
        db: Database session

    Returns:
        Updated user data
    """
    current_password = password_data.get("current_password")
    new_password = password_data.get("new_password")

    if not current_password or not new_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Both current_password and new_password are required"
        )

    result = await AuthService.change_password(
        db, current_user.id, current_password, new_password, current_user
    )

    # Invalidate user's profile cache
    if request.app.state.cache_service:
        request.app.state.cache_service.invalidate_user_cache(str(current_user.id))

    return result

@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
async def delete_current_user(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> None:
    """
    Delete current user account

    Args:
        current_user: Authenticated user
        db: Database session
    """
    await AuthService.delete_user(db, current_user.id, current_user)

@router.post("/refresh", response_model=Token)
async def refresh_tokens(
    refresh_token_data: dict,
    db: AsyncSession = Depends(get_db)
) -> Token:
    """
    Refresh access token using refresh token

    Args:
        refresh_token_data: Dictionary containing refresh_token
        db: Database session

    Returns:
        New JWT tokens
    """
    refresh_token = refresh_token_data.get("refresh_token")
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="refresh_token is required"
        )

    tokens = await AuthService.refresh_tokens(refresh_token, db)
    return Token(**tokens)

@router.get("/users/{user_id}", response_model=UserRead)
@cache_response(ttl=RedisCacheService.SHORT_TTL)  # 5 minutes
async def get_user_by_id(
    request: Request,
    user_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> UserRead:
    """
    Get user by ID (admin only)

    Args:
        user_id: User ID
        current_user: Authenticated user
        db: Database session

    Returns:
        User data
    """
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )

    user = await AuthService.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user

@router.get("/users/username/{username}", response_model=UserRead)
@cache_response(ttl=RedisCacheService.SHORT_TTL)  # 5 minutes
async def get_user_by_username(
    request: Request,
    username: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> UserRead:
    """
    Get user by username (admin only)

    Args:
        username: Username
        current_user: Authenticated user
        db: Database session

    Returns:
        User data
    """
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )

    user = await AuthService.get_user_by_username(db, username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user