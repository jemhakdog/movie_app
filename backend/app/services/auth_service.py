from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update
from datetime import datetime
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate, UserRead
from app.core.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    create_refresh_token,
    get_token_expiration_time,
    get_refresh_token_expiration_time
)
from app.core.exceptions import AuthException
from fastapi import status

class AuthService:
    """Authentication service for user management"""

    @staticmethod
    async def create_user(db: AsyncSession, user_data: UserCreate) -> UserRead:
        """Create a new user"""
        # Check if username or email already exists
        existing_user = await db.execute(
            select(User).where(
                (User.username == user_data.username) |
                (User.email == user_data.email)
            )
        )
        existing_user = existing_user.scalar_one_or_none()

        if existing_user:
            if existing_user.username == user_data.username:
                raise AuthException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Username already registered"
                )
            else:
                raise AuthException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already registered"
                )

        # Hash password
        hashed_password = get_password_hash(user_data.password)

        # Create user
        new_user = User(
            username=user_data.username,
            email=user_data.email,
            hashed_password=hashed_password,
            full_name=user_data.full_name,
            is_active=True,
            is_superuser=False
        )

        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)

        return UserRead.from_orm(new_user)

    @staticmethod
    async def authenticate_user(db: AsyncSession, username: str, password: str) -> Optional[User]:
        """Authenticate a user"""
        result = await db.execute(select(User).where(User.username == username))
        user = result.scalar_one_or_none()

        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None

        return user

    @staticmethod
    async def update_user(db: AsyncSession, user_id: int, user_data: UserUpdate, current_user: User) -> UserRead:
        """Update user information"""
        if current_user.id != user_id and not current_user.is_superuser:
            raise AuthException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to update this user"
            )

        # Check if username or email already exists (excluding current user)
        if user_data.username or user_data.email:
            existing_user = await db.execute(
                select(User).where(
                    (User.username == user_data.username) |
                    (User.email == user_data.email)
                ).where(User.id != user_id)
            )
            existing_user = existing_user.scalar_one_or_none()

            if existing_user:
                if existing_user.username == user_data.username:
                    raise AuthException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Username already registered"
                    )
                else:
                    raise AuthException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Email already registered"
                    )

        # Update user data
        update_data = user_data.dict(exclude_unset=True)
        if 'password' in update_data:
            update_data['hashed_password'] = get_password_hash(update_data.pop('password'))

        await db.execute(
            update(User)
            .where(User.id == user_id)
            .values(**update_data)
        )

        # Get updated user
        result = await db.execute(select(User).where(User.id == user_id))
        updated_user = result.scalar_one()
        await db.commit()

        return UserRead.from_orm(updated_user)

    @staticmethod
    async def get_user_by_id(db: AsyncSession, user_id: int) -> Optional[UserRead]:
        """Get user by ID"""
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if user:
            return UserRead.from_orm(user)
        return None

    @staticmethod
    async def get_user_by_username(db: AsyncSession, username: str) -> Optional[UserRead]:
        """Get user by username"""
        result = await db.execute(select(User).where(User.username == username))
        user = result.scalar_one_or_none()

        if user:
            return UserRead.from_orm(user)
        return None

    @staticmethod
    def create_tokens(user: User) -> dict:
        """Create access and refresh tokens for a user"""
        access_token_expires = get_token_expiration_time()
        refresh_token_expires = get_refresh_token_expiration_time()

        access_token = create_access_token(
            data={"sub": user.username},
            expires_delta=access_token_expires
        )

        refresh_token = create_refresh_token(
            data={"sub": user.username},
            expires_delta=refresh_token_expires
        )

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }

    @staticmethod
    async def update_last_login(db: AsyncSession, user_id: int) -> None:
        """Update user's last login time"""
        await db.execute(
            update(User)
            .where(User.id == user_id)
            .values(last_login=datetime.utcnow())
        )
        await db.commit()

    @staticmethod
    async def change_password(db: AsyncSession, user_id: int, current_password: str, new_password: str, current_user: User) -> UserRead:
        """Change user password"""
        if current_user.id != user_id and not current_user.is_superuser:
            raise AuthException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to change this user's password"
            )

        # Get current user
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            raise AuthException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        # Verify current password
        if not verify_password(current_password, user.hashed_password):
            raise AuthException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Current password is incorrect"
            )

        # Update password
        hashed_password = get_password_hash(new_password)
        await db.execute(
            update(User)
            .where(User.id == user_id)
            .values(hashed_password=hashed_password)
        )

        # Get updated user
        result = await db.execute(select(User).where(User.id == user_id))
        updated_user = result.scalar_one()
        await db.commit()

        return UserRead.from_orm(updated_user)

    @staticmethod
    async def delete_user(db: AsyncSession, user_id: int, current_user: User) -> None:
        """Delete a user"""
        if current_user.id != user_id and not current_user.is_superuser:
            raise AuthException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to delete this user"
            )

        # Get user to delete
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            raise AuthException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        await db.delete(user)
        await db.commit()

    @staticmethod
    async def refresh_tokens(refresh_token: str, db: AsyncSession) -> dict:
        """Refresh access token using refresh token"""
        from app.core.security import verify_refresh_token

        # Verify refresh token
        username = verify_refresh_token(refresh_token)
        if not username:
            raise AuthException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )

        # Get user from database
        result = await db.execute(select(User).where(User.username == username))
        user = result.scalar_one_or_none()
        if not user:
            raise AuthException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )

        # Create new tokens
        return AuthService.create_tokens(user)