import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.main import app
from app.database import get_db, AsyncSessionLocal
from app.models.user import User
from app.models.library import WatchlistItem, ViewingHistory
from app.services.auth_service import AuthService
from app.schemas.user import UserCreate
from app.schemas.library import WatchlistItemCreate, ViewingHistoryCreate
from datetime import datetime

client = TestClient(app)

# Test data
TEST_USER_DATA = {
    "username": "testuser",
    "email": "test@example.com",
    "password": "testpassword123",
    "full_name": "Test User"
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
    "metadata": {"season": 1, "episode": 1}
}

@pytest.mark.asyncio
async def test_library_endpoints():
    """Test all library endpoints"""
    async with AsyncSessionLocal() as db:
        # Clean up any existing test data
        await db.execute(text("DELETE FROM watchlist_items WHERE user_id IN (SELECT id FROM users WHERE username = :username)"), {"username": TEST_USER_DATA["username"]})
        await db.execute(text("DELETE FROM viewing_history WHERE user_id IN (SELECT id FROM users WHERE username = :username)"), {"username": TEST_USER_DATA["username"]})
        await db.execute(text("DELETE FROM users WHERE username = :username"), {"username": TEST_USER_DATA["username"]})
        await db.commit()

        # Create test user
        user_data = UserCreate(**TEST_USER_DATA)
        created_user = await AuthService.create_user(db, user_data)

        # Get JWT token for authentication
        user = await AuthService.authenticate_user(db, TEST_USER_DATA["username"], TEST_USER_DATA["password"])
        if not user:
            pytest.fail("Failed to authenticate test user")

        # Create access token
        tokens = AuthService.create_tokens(user)
        access_token = tokens["access_token"]

        # Test watchlist endpoints
        headers = {"Authorization": f"Bearer {access_token}"}

        # Test 1: Get empty watchlist
        response = client.get("/api/v1/library/watchlist", headers=headers)
        assert response.status_code == 200
        assert response.json() == []

        # Test 2: Add item to watchlist
        response = client.post("/api/v1/library/watchlist", json=WATCHLIST_ITEM_DATA, headers=headers)
        assert response.status_code == 201
        watchlist_item = response.json()
        assert watchlist_item["media_id"] == WATCHLIST_ITEM_DATA["media_id"]
        assert watchlist_item["title"] == WATCHLIST_ITEM_DATA["title"]

        # Test 3: Get watchlist with item
        response = client.get("/api/v1/library/watchlist", headers=headers)
        assert response.status_code == 200
        assert len(response.json()) == 1

        # Test 4: Remove item from watchlist
        item_id = watchlist_item["id"]
        response = client.delete(f"/api/v1/library/watchlist/{item_id}", headers=headers)
        assert response.status_code == 204

        # Test 5: Get empty watchlist again
        response = client.get("/api/v1/library/watchlist", headers=headers)
        assert response.status_code == 200
        assert response.json() == []

        # Test viewing history endpoints
        # Test 6: Get empty history
        response = client.get("/api/v1/library/history", headers=headers)
        assert response.status_code == 200
        assert response.json() == []

        # Test 7: Log viewing history
        response = client.post("/api/v1/library/history", json=HISTORY_ITEM_DATA, headers=headers)
        assert response.status_code == 201
        history_item = response.json()
        assert history_item["media_id"] == HISTORY_ITEM_DATA["media_id"]
        assert history_item["is_completed"] == HISTORY_ITEM_DATA["is_completed"]

        # Test 8: Get history with item
        response = client.get("/api/v1/library/history", headers=headers)
        assert response.status_code == 200
        assert len(response.json()) == 1

        # Test 9: Clear history
        response = client.delete("/api/v1/library/history", headers=headers)
        assert response.status_code == 204

        # Test 10: Get empty history again
        response = client.get("/api/v1/library/history", headers=headers)
        assert response.status_code == 200
        assert response.json() == []

        # Test 11: Get library stats (should be empty)
        response = client.get("/api/v1/library/stats", headers=headers)
        assert response.status_code == 200
        stats = response.json()
        assert stats["watchlist_count"] == 0
        assert stats["history_count"] == 0
        assert stats["completed_items"] == 0

        # Clean up test data
        await db.execute(text("DELETE FROM users WHERE username = :username"), {"username": TEST_USER_DATA["username"]})
        await db.commit()

if __name__ == "__main__":
    import asyncio
    asyncio.run(test_library_endpoints())
    print("All library endpoint tests passed!")