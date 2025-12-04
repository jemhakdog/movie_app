import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession
from app.main import app
from app.database import get_db, AsyncSessionLocal
from app.models.user import User
from app.services.auth_service import AuthService
from app.schemas.user import UserCreate
from app.schemas.library import WatchlistItemCreate, ViewingHistoryCreate
from app.services.library_service import LibraryService

client = TestClient(app)

# Test data
TEST_USER_DATA = {
    "username": "testuser_simple",
    "email": "test_simple@example.com",
    "password": "testpassword123",
    "full_name": "Test User Simple"
}

WATCHLIST_ITEM_DATA = {
    "media_id": 12345,
    "media_type": "movie",
    "title": "Test Movie",
    "poster_path": "/test.jpg",
    "overview": "This is a test movie",
    "release_date": "2023-01-01"
}

HISTORY_ITEM_DATA = {
    "media_id": 67890,
    "media_type": "tv",
    "title": "Test TV Show",
    "poster_path": "/test_tv.jpg",
    "overview": "This is a test TV show",
    "release_date": "2023-01-01",
    "duration_watched": 1800,
    "is_completed": True,
    "extra_data": {"season": 1, "episode": 1}
}

@pytest.mark.asyncio
async def test_library_service_directly():
    """Test library service directly without HTTP endpoints"""
    async with AsyncSessionLocal() as db:
        # Clean up any existing test data using service methods
        try:
            # Try to get and delete existing user
            existing_user = await AuthService.get_user_by_username(db, TEST_USER_DATA["username"])
            if existing_user:
                await db.execute("DELETE FROM users WHERE username = :username", {"username": TEST_USER_DATA["username"]})
                await db.commit()
        except:
            pass

        # Create test user
        user_data = UserCreate(**TEST_USER_DATA)
        created_user = await AuthService.create_user(db, user_data)
        user_id = created_user.id

        # Test watchlist service methods
        # Test 1: Get empty watchlist
        watchlist = await LibraryService.get_watchlist(db, user_id)
        assert len(watchlist) == 0

        # Test 2: Add item to watchlist
        watchlist_item_data = WatchlistItemCreate(**WATCHLIST_ITEM_DATA)
        added_item = await LibraryService.add_to_watchlist(db, user_id, watchlist_item_data)
        assert added_item.media_id == WATCHLIST_ITEM_DATA["media_id"]
        assert added_item.title == WATCHLIST_ITEM_DATA["title"]

        # Test 3: Get watchlist with item
        watchlist = await LibraryService.get_watchlist(db, user_id)
        assert len(watchlist) == 1

        # Test 4: Remove item from watchlist
        success = await LibraryService.remove_from_watchlist(db, user_id, added_item.id)
        assert success == True

        # Test 5: Get empty watchlist again
        watchlist = await LibraryService.get_watchlist(db, user_id)
        assert len(watchlist) == 0

        # Test viewing history service methods
        # Test 6: Get empty history
        history = await LibraryService.get_viewing_history(db, user_id)
        assert len(history) == 0

        # Test 7: Log viewing history
        history_item_data = ViewingHistoryCreate(**HISTORY_ITEM_DATA)
        logged_item = await LibraryService.log_viewing_history(db, user_id, history_item_data)
        assert logged_item.media_id == HISTORY_ITEM_DATA["media_id"]
        assert logged_item.is_completed == HISTORY_ITEM_DATA["is_completed"]

        # Test 8: Get history with item
        history = await LibraryService.get_viewing_history(db, user_id)
        assert len(history) == 1

        # Test 9: Clear history
        success = await LibraryService.clear_viewing_history(db, user_id)
        assert success == True

        # Test 10: Get empty history again
        history = await LibraryService.get_viewing_history(db, user_id)
        assert len(history) == 0

        # Test 11: Get library stats (should be empty)
        stats = await LibraryService.get_library_stats(db, user_id)
        assert stats.watchlist_count == 0
        assert stats.history_count == 0
        assert stats.completed_items == 0

        # Clean up test data
        await db.execute("DELETE FROM users WHERE username = :username", {"username": TEST_USER_DATA["username"]})
        await db.commit()

        print("All library service tests passed!")

if __name__ == "__main__":
    import asyncio
    asyncio.run(test_library_service_directly())