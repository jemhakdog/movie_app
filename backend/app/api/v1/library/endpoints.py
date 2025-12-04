from fastapi import APIRouter, Depends, status, HTTPException, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from app.database import get_db
from app.schemas.library import (
    WatchlistItemCreate, WatchlistItemRead, WatchlistItemUpdate,
    ViewingHistoryCreate, ViewingHistoryRead, ViewingHistoryUpdate,
    LibraryStats
)
from app.services.library_service import LibraryService
from app.core.security import get_current_active_user
from app.models.user import User
from app.services.cache_service import cache_response, RedisCacheService

router = APIRouter()

@router.get("/watchlist", response_model=List[WatchlistItemRead])
async def get_watchlist(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> List[WatchlistItemRead]:
    """
    Get the user's saved watchlist

    Args:
        current_user: Authenticated user
        db: Database session

    Returns:
        List of watchlist items
    """
    return await LibraryService.get_watchlist(db, current_user.id)

@router.post("/watchlist", response_model=WatchlistItemRead, status_code=status.HTTP_201_CREATED)
async def add_to_watchlist(
    request: Request,
    item_data: WatchlistItemCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> WatchlistItemRead:
    """
    Add a movie/show to the watchlist

    Args:
        item_data: Watchlist item data
        current_user: Authenticated user
        db: Database session

    Returns:
        Created watchlist item
    """
    result = await LibraryService.add_to_watchlist(db, current_user.id, item_data)

    # Invalidate user's watchlist cache
    if request.app.state.cache_service:
        request.app.state.cache_service.invalidate_user_cache(str(current_user.id))

    return result

@router.delete("/watchlist/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_from_watchlist(
    request: Request,
    item_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> None:
    """
    Remove an item from the watchlist

    Args:
        item_id: ID of the watchlist item to remove
        current_user: Authenticated user
        db: Database session

    Returns:
        None
    """
    success = await LibraryService.remove_from_watchlist(db, current_user.id, item_id)

    # Invalidate user's watchlist cache
    if request.app.state.cache_service:
        request.app.state.cache_service.invalidate_user_cache(str(current_user.id))

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Watchlist item not found"
        )

@router.get("/history", response_model=List[ViewingHistoryRead])
async def get_viewing_history(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    limit: Optional[int] = Query(100, description="Maximum number of history items to return")
) -> List[ViewingHistoryRead]:
    """
    Get user's viewing history

    Args:
        current_user: Authenticated user
        db: Database session
        limit: Maximum number of history items to return

    Returns:
        List of viewing history items
    """
    return await LibraryService.get_viewing_history(db, current_user.id, limit)

@router.post("/history", response_model=ViewingHistoryRead, status_code=status.HTTP_201_CREATED)
async def log_viewing_history(
    request: Request,
    history_data: ViewingHistoryCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> ViewingHistoryRead:
    """
    Log that a user watched an item

    Args:
        history_data: Viewing history data
        current_user: Authenticated user
        db: Database session

    Returns:
        Created viewing history item
    """
    result = await LibraryService.log_viewing_history(db, current_user.id, history_data)

    # Invalidate user's history cache
    if request.app.state.cache_service:
        request.app.state.cache_service.invalidate_user_cache(str(current_user.id))

    return result

@router.delete("/history", status_code=status.HTTP_204_NO_CONTENT)
async def clear_viewing_history(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> None:
    """
    Clear viewing history

    Args:
        current_user: Authenticated user
        db: Database session

    Returns:
        None
    """
    success = await LibraryService.clear_viewing_history(db, current_user.id)

    # Invalidate user's history cache
    if request.app.state.cache_service:
        request.app.state.cache_service.invalidate_user_cache(str(current_user.id))

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No viewing history found to clear"
        )

@router.get("/stats", response_model=LibraryStats)
@cache_response(ttl=RedisCacheService.MEDIUM_TTL)  # 1 hour
async def get_library_stats(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> LibraryStats:
    """
    Get statistics about user's library

    Args:
        current_user: Authenticated user
        db: Database session

    Returns:
        Library statistics
    """
    return await LibraryService.get_library_stats(db, current_user.id)

@router.delete("/watchlist/media/{media_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_from_watchlist_by_media_id(
    request: Request,
    media_id: int,
    media_type: str = Query(..., description="Type of media (movie, tv, etc.)"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
) -> None:
    """
    Remove an item from watchlist by media ID and type

    Args:
        media_id: Media ID to remove
        media_type: Type of media
        current_user: Authenticated user
        db: Database session

    Returns:
        None
    """
    success = await LibraryService.remove_from_watchlist_by_media_id(db, current_user.id, media_id, media_type)

    # Invalidate user's watchlist cache
    if request.app.state.cache_service:
        request.app.state.cache_service.invalidate_user_cache(str(current_user.id))

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Watchlist item not found"
        )