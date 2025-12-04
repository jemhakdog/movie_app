from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class MediaItemBase(BaseModel):
    """Base schema for media items"""
    media_id: int = Field(..., description="TMDB ID or similar identifier")
    media_type: str = Field(..., description="Type of media (movie, tv, etc.)")
    title: str = Field(..., description="Title of the media")
    poster_path: Optional[str] = Field(None, description="Path to poster image")
    overview: Optional[str] = Field(None, description="Brief description of the media")
    release_date: Optional[str] = Field(None, description="Release date of the media")

class WatchlistItemCreate(MediaItemBase):
    """Schema for creating a watchlist item"""
    pass

class WatchlistItemRead(MediaItemBase):
    """Schema for reading a watchlist item"""
    id: int
    user_id: int
    added_at: datetime
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class WatchlistItemUpdate(BaseModel):
    """Schema for updating a watchlist item"""
    title: Optional[str] = None
    poster_path: Optional[str] = None
    overview: Optional[str] = None
    release_date: Optional[str] = None

class ViewingHistoryCreate(MediaItemBase):
    """Schema for creating a viewing history item"""
    duration_watched: Optional[int] = Field(None, description="Duration watched in seconds")
    is_completed: bool = Field(False, description="Whether the media was fully watched")
    extra_data: Optional[dict] = Field(None, description="Additional metadata")

class ViewingHistoryRead(MediaItemBase):
    """Schema for reading a viewing history item"""
    id: int
    user_id: int
    watched_at: datetime
    duration_watched: Optional[int]
    is_completed: bool
    metadata: Optional[dict]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ViewingHistoryUpdate(BaseModel):
    """Schema for updating a viewing history item"""
    duration_watched: Optional[int] = None
    is_completed: Optional[bool] = None
    extra_data: Optional[dict] = None

class LibraryStats(BaseModel):
    """Schema for library statistics"""
    watchlist_count: int = 0
    history_count: int = 0
    total_watch_time: int = 0  # in seconds
    completed_items: int = 0