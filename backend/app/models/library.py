from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from .base import Base, TimestampMixin
from datetime import datetime

class WatchlistItem(Base, TimestampMixin):
    """Model for user's watchlist items"""

    __tablename__ = "watchlist_items"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    media_id = Column(Integer, nullable=False)  # TMDB ID or similar
    media_type = Column(String(20), nullable=False)  # movie, tv, etc.
    title = Column(String(255), nullable=False)
    poster_path = Column(String(255), nullable=True)
    overview = Column(String(1000), nullable=True)
    release_date = Column(String(50), nullable=True)
    added_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationship to user
    user = relationship("User", back_populates="watchlist_items")

    def __repr__(self):
        return f"<WatchlistItem(id={self.id}, user_id={self.user_id}, media_id={self.media_id}, title='{self.title}')>"

class ViewingHistory(Base, TimestampMixin):
    """Model for user's viewing history"""

    __tablename__ = "viewing_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    media_id = Column(Integer, nullable=False)  # TMDB ID or similar
    media_type = Column(String(20), nullable=False)  # movie, tv, etc.
    title = Column(String(255), nullable=False)
    poster_path = Column(String(255), nullable=True)
    watched_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    duration_watched = Column(Integer, nullable=True)  # in seconds
    is_completed = Column(Boolean, default=False, nullable=False)
    extra_data = Column(JSON, nullable=True)  # Additional metadata like season, episode, etc.

    # Relationship to user
    user = relationship("User", back_populates="viewing_history")

    def __repr__(self):
        return f"<ViewingHistory(id={self.id}, user_id={self.user_id}, media_id={self.media_id}, title='{self.title}')>"