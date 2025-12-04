from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import delete, desc
from typing import List, Optional
from app.models.library import WatchlistItem, ViewingHistory
from app.models.user import User
from app.schemas.library import (
    WatchlistItemCreate, WatchlistItemRead, WatchlistItemUpdate,
    ViewingHistoryCreate, ViewingHistoryRead, ViewingHistoryUpdate,
    LibraryStats
)
from datetime import datetime

class LibraryService:
    """Service for handling user library operations"""

    @staticmethod
    async def get_watchlist(db: AsyncSession, user_id: int) -> List[WatchlistItemRead]:
        """Get all watchlist items for a user"""
        result = await db.execute(
            select(WatchlistItem).where(WatchlistItem.user_id == user_id)
        )
        items = result.scalars().all()
        return [WatchlistItemRead.from_orm(item) for item in items]

    @staticmethod
    async def add_to_watchlist(
        db: AsyncSession,
        user_id: int,
        item_data: WatchlistItemCreate
    ) -> WatchlistItemRead:
        """Add an item to user's watchlist"""
        # Check if item already exists in watchlist
        existing_item = await db.execute(
            select(WatchlistItem).where(
                WatchlistItem.user_id == user_id,
                WatchlistItem.media_id == item_data.media_id,
                WatchlistItem.media_type == item_data.media_type
            )
        )
        existing_item = existing_item.scalar_one_or_none()

        if existing_item:
            # Update existing item instead of creating duplicate
            for key, value in item_data.dict().items():
                setattr(existing_item, key, value)
            existing_item.updated_at = datetime.utcnow()
            await db.commit()
            await db.refresh(existing_item)
            return WatchlistItemRead.from_orm(existing_item)

        # Create new watchlist item
        watchlist_item = WatchlistItem(
            user_id=user_id,
            **item_data.dict()
        )
        db.add(watchlist_item)
        await db.commit()
        await db.refresh(watchlist_item)
        return WatchlistItemRead.from_orm(watchlist_item)

    @staticmethod
    async def remove_from_watchlist(
        db: AsyncSession,
        user_id: int,
        item_id: int
    ) -> bool:
        """Remove an item from user's watchlist"""
        result = await db.execute(
            delete(WatchlistItem)
            .where(WatchlistItem.id == item_id, WatchlistItem.user_id == user_id)
        )
        await db.commit()
        return result.rowcount > 0

    @staticmethod
    async def get_viewing_history(
        db: AsyncSession,
        user_id: int,
        limit: Optional[int] = None
    ) -> List[ViewingHistoryRead]:
        """Get viewing history for a user"""
        query = select(ViewingHistory).where(ViewingHistory.user_id == user_id)
        if limit:
            query = query.order_by(desc(ViewingHistory.watched_at)).limit(limit)

        result = await db.execute(query)
        items = result.scalars().all()
        return [ViewingHistoryRead.from_orm(item) for item in items]

    @staticmethod
    async def log_viewing_history(
        db: AsyncSession,
        user_id: int,
        history_data: ViewingHistoryCreate
    ) -> ViewingHistoryRead:
        """Log that a user watched an item"""
        # Check if this media item already exists in history
        existing_item = await db.execute(
            select(ViewingHistory).where(
                ViewingHistory.user_id == user_id,
                ViewingHistory.media_id == history_data.media_id,
                ViewingHistory.media_type == history_data.media_type
            )
        )
        existing_item = existing_item.scalar_one_or_none()

        if existing_item:
            # Update existing history item
            existing_item.watched_at = datetime.utcnow()
            existing_item.duration_watched = history_data.duration_watched if history_data.duration_watched is not None else existing_item.duration_watched
            existing_item.is_completed = history_data.is_completed
            existing_item.extra_data = history_data.extra_data if history_data.extra_data is not None else existing_item.extra_data
            existing_item.updated_at = datetime.utcnow()
            await db.commit()
            await db.refresh(existing_item)
            return ViewingHistoryRead.from_orm(existing_item)

        # Create new history item
        history_item = ViewingHistory(
            user_id=user_id,
            watched_at=datetime.utcnow(),
            media_id=history_data.media_id,
            media_type=history_data.media_type,
            title=history_data.title,
            poster_path=history_data.poster_path,
            duration_watched=history_data.duration_watched,
            is_completed=history_data.is_completed,
            extra_data=history_data.extra_data
        )
        db.add(history_item)
        await db.commit()
        await db.refresh(history_item)
        return ViewingHistoryRead.from_orm(history_item)

    @staticmethod
    async def clear_viewing_history(
        db: AsyncSession,
        user_id: int
    ) -> bool:
        """Clear all viewing history for a user"""
        result = await db.execute(
            delete(ViewingHistory).where(ViewingHistory.user_id == user_id)
        )
        await db.commit()
        return result.rowcount > 0

    @staticmethod
    async def get_library_stats(
        db: AsyncSession,
        user_id: int
    ) -> LibraryStats:
        """Get statistics about user's library"""
        # Get watchlist count
        watchlist_result = await db.execute(
            select(WatchlistItem).where(WatchlistItem.user_id == user_id)
        )
        watchlist_count = len(watchlist_result.scalars().all())

        # Get history count and stats
        history_result = await db.execute(
            select(ViewingHistory).where(ViewingHistory.user_id == user_id)
        )
        history_items = history_result.scalars().all()
        history_count = len(history_items)
        total_watch_time = sum((item.duration_watched or 0) for item in history_items)
        completed_items = sum(1 for item in history_items if item.is_completed)

        return LibraryStats(
            watchlist_count=watchlist_count,
            history_count=history_count,
            total_watch_time=total_watch_time,
            completed_items=completed_items
        )

    @staticmethod
    async def remove_from_watchlist_by_media_id(
        db: AsyncSession,
        user_id: int,
        media_id: int,
        media_type: str
    ) -> bool:
        """Remove an item from watchlist by media ID and type"""
        result = await db.execute(
            delete(WatchlistItem).where(
                WatchlistItem.user_id == user_id,
                WatchlistItem.media_id == media_id,
                WatchlistItem.media_type == media_type
            )
        )
        await db.commit()
        return result.rowcount > 0