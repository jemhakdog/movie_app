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
import json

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

# Additional test data for comprehensive testing
WATCHLIST_ITEM_DATA_2 = {
    "media_id": 54321,
    "media_type": "tv",
    "title": "Test TV Show 2",
    "poster_path": "/test2.jpg",
    "overview": "This is another test TV show",
    "release_date": "2023-02-01"
}

HISTORY_ITEM_DATA_2 = {
    "media_id": 98765,
    "media_type": "movie",
    "title": "Test Movie 2",
    "poster_path": "/test_movie2.jpg",
    "overview": "This is another test movie",
    "release_date": "2023-02-01",
    "duration_watched": 3600,
    "is_completed": False,
    "metadata": {"genre": "action"}
}

INVALID_WATCHLIST_DATA = {
    "media_type": "movie",  # Missing required media_id
    "title": "Invalid Movie",
}
@pytest.mark.asyncio
async def test_watchlist_endpoints_comprehensive():
    """Comprehensive tests for watchlist endpoints"""
    async with AsyncSessionLocal() as session:
        # Clean up any existing test data
        await session.execute(text("DELETE FROM watchlist_items WHERE user_id IN (SELECT id FROM users WHERE username = :username)"), {"username": TEST_USER_DATA["username"]})
        await session.execute(text("DELETE FROM viewing_history WHERE user_id IN (SELECT id FROM users WHERE username = :username)"), {"username": TEST_USER_DATA["username"]})
        await session.execute(text("DELETE FROM users WHERE username = :username"), {"username": TEST_USER_DATA["username"]})
        await session.commit()

        # Create test user
        user_data = UserCreate(**TEST_USER_DATA)
        created_user = await AuthService.create_user(session, user_data)

        # Get JWT token for authentication
        user = await AuthService.authenticate_user(session, TEST_USER_DATA["username"], TEST_USER_DATA["password"])
        if not user:
            pytest.fail("Failed to authenticate test user")

        # Create access token
        tokens = AuthService.create_tokens(user)
        access_token = tokens["access_token"]

        headers = {"Authorization": f"Bearer {access_token}"}

        # Test 1: Get empty watchlist
        response = client.get("/api/v1/library/watchlist", headers=headers)
        assert response.status_code == 200
        assert response.json() == []

        # Test 2: Add valid item to watchlist
        response = client.post("/api/v1/library/watchlist", json=WATCHLIST_ITEM_DATA, headers=headers)
        assert response.status_code == 201
        watchlist_item = response.json()
        assert watchlist_item["media_id"] == WATCHLIST_ITEM_DATA["media_id"]
        assert watchlist_item["title"] == WATCHLIST_ITEM_DATA["title"]
        assert watchlist_item["media_type"] == WATCHLIST_ITEM_DATA["media_type"]
        assert "id" in watchlist_item
        assert "user_id" in watchlist_item
        assert "added_at" in watchlist_item

        # Test 3: Get watchlist with item
        response = client.get("/api/v1/library/watchlist", headers=headers)
        assert response.status_code == 200
        assert len(response.json()) == 1

        # Test 4: Add duplicate item (should update existing)
        response = client.post("/api/v1/library/watchlist", json=WATCHLIST_ITEM_DATA, headers=headers)
        assert response.status_code == 201
        updated_item = response.json()
        assert updated_item["media_id"] == WATCHLIST_ITEM_DATA["media_id"]
        assert len(response.json()) == 1  # Should still be 1 item

        # Test 5: Add second item
        response = client.post("/api/v1/library/watchlist", json=WATCHLIST_ITEM_DATA_2, headers=headers)
        assert response.status_code == 201
        second_item = response.json()
        assert second_item["media_id"] == WATCHLIST_ITEM_DATA_2["media_id"]

        # Test 6: Get watchlist with multiple items
        response = client.get("/api/v1/library/watchlist", headers=headers)
        assert response.status_code == 200
        items = response.json()
        assert len(items) == 2

        # Test 7: Remove item from watchlist
        item_id = watchlist_item["id"]
        response = client.delete(f"/api/v1/library/watchlist/{item_id}", headers=headers)
        assert response.status_code == 204

        # Test 8: Get watchlist after removal
        response = client.get("/api/v1/library/watchlist", headers=headers)
        assert response.status_code == 200
        assert len(response.json()) == 1

        # Test 9: Try to remove non-existent item
        response = client.delete(f"/api/v1/library/watchlist/999999", headers=headers)
        assert response.status_code == 404
        assert "Watchlist item not found" in response.json()["detail"]

        # Test 10: Remove item by media ID and type
        media_id = WATCHLIST_ITEM_DATA_2["media_id"]
        media_type = WATCHLIST_ITEM_DATA_2["media_type"]
        response = client.delete(f"/api/v1/library/watchlist/media/{media_id}?media_type={media_type}", headers=headers)
        assert response.status_code == 204

        # Test 11: Get empty watchlist again
        response = client.get("/api/v1/library/watchlist", headers=headers)
        assert response.status_code == 200
        assert response.json() == []

        # Clean up test data
        await session.execute("DELETE FROM users WHERE username = :username", {"username": TEST_USER_DATA["username"]})
        await session.commit()

INVALID_HISTORY_DATA = {
    "media_id": "invalid_id",  # Invalid media_id type
    "media_type": "tv",
    "title": "Invalid TV Show",
}

@pytest.mark.asyncio
async def test_viewing_history_endpoints_comprehensive():
    """Comprehensive tests for viewing history endpoints"""
    async with AsyncSessionLocal() as session:
        # Clean up any existing test data
        await session.execute("DELETE FROM watchlist_items WHERE user_id IN (SELECT id FROM users WHERE username = :username)", {"username": TEST_USER_DATA["username"]})
        await session.execute("DELETE FROM viewing_history WHERE user_id IN (SELECT id FROM users WHERE username = :username)", {"username": TEST_USER_DATA["username"]})
        await session.execute("DELETE FROM users WHERE username = :username", {"username": TEST_USER_DATA["username"]})
        await session.commit()

        # Create test user
        user_data = UserCreate(**TEST_USER_DATA)
        created_user = await AuthService.create_user(session, user_data)

        # Get JWT token for authentication
        user = await AuthService.authenticate_user(session, TEST_USER_DATA["username"], TEST_USER_DATA["password"])
        if not user:
            pytest.fail("Failed to authenticate test user")

        # Create access token
        tokens = AuthService.create_tokens(user)
        access_token = tokens["access_token"]

        headers = {"Authorization": f"Bearer {access_token}"}

        # Test 1: Get empty history
        response = client.get("/api/v1/library/history", headers=headers)
        assert response.status_code == 200
        assert response.json() == []

        # Test 2: Log valid viewing history item
        response = client.post("/api/v1/library/history", json=HISTORY_ITEM_DATA, headers=headers)
        assert response.status_code == 201
        history_item = response.json()
        assert history_item["media_id"] == HISTORY_ITEM_DATA["media_id"]
        assert history_item["title"] == HISTORY_ITEM_DATA["title"]
        assert history_item["media_type"] == HISTORY_ITEM_DATA["media_type"]
        assert history_item["is_completed"] == HISTORY_ITEM_DATA["is_completed"]
        assert history_item["duration_watched"] == HISTORY_ITEM_DATA["duration_watched"]
        assert "id" in history_item
        assert "user_id" in history_item
        assert "watched_at" in history_item

        # Test 3: Get history with item
        response = client.get("/api/v1/library/history", headers=headers)
        assert response.status_code == 200
        assert len(response.json()) == 1

        # Test 4: Log duplicate history item (should update existing)
        response = client.post("/api/v1/library/history", json=HISTORY_ITEM_DATA, headers=headers)
        assert response.status_code == 201
        updated_item = response.json()
        assert updated_item["media_id"] == HISTORY_ITEM_DATA["media_id"]
        assert len(response.json()) == 1  # Should still be 1 item

        # Test 5: Log second history item
        response = client.post("/api/v1/library/history", json=HISTORY_ITEM_DATA_2, headers=headers)
        assert response.status_code == 201
        second_item = response.json()
        assert second_item["media_id"] == HISTORY_ITEM_DATA_2["media_id"]

        # Test 6: Get history with multiple items
        response = client.get("/api/v1/library/history", headers=headers)
        assert response.status_code == 200
        items = response.json()
        assert len(items) == 2

        # Test 7: Test history with limit parameter
        response = client.get("/api/v1/library/history?limit=1", headers=headers)
        assert response.status_code == 200
        assert len(response.json()) == 1

        # Test 8: Clear viewing history
        response = client.delete("/api/v1/library/history", headers=headers)
        assert response.status_code == 204

        # Test 9: Get empty history after clear
        response = client.get("/api/v1/library/history", headers=headers)
        assert response.status_code == 200
        assert response.json() == []

        # Test 10: Try to clear empty history (should fail)
        response = client.delete("/api/v1/library/history", headers=headers)
        assert response.status_code == 404
        assert "No viewing history found to clear" in response.json()["detail"]

        # Clean up test data
        await session.execute("DELETE FROM users WHERE username = :username", {"username": TEST_USER_DATA["username"]})
        await session.commit()

@pytest.mark.asyncio
async def test_library_stats_endpoints_comprehensive():
    """Comprehensive tests for library statistics endpoints"""
    async with AsyncSessionLocal() as session:
        # Clean up any existing test data
        await session.execute("DELETE FROM watchlist_items WHERE user_id IN (SELECT id FROM users WHERE username = :username)", {"username": TEST_USER_DATA["username"]})
        await session.execute("DELETE FROM viewing_history WHERE user_id IN (SELECT id FROM users WHERE username = :username)", {"username": TEST_USER_DATA["username"]})
        await session.execute("DELETE FROM users WHERE username = :username", {"username": TEST_USER_DATA["username"]})
        await session.commit()

        # Create test user
        user_data = UserCreate(**TEST_USER_DATA)
        created_user = await AuthService.create_user(session, user_data)

        # Get JWT token for authentication
        user = await AuthService.authenticate_user(session, TEST_USER_DATA["username"], TEST_USER_DATA["password"])
        if not user:
            pytest.fail("Failed to authenticate test user")

        # Create access token
        tokens = AuthService.create_tokens(user)
        access_token = tokens["access_token"]

        headers = {"Authorization": f"Bearer {access_token}"}

        # Test 1: Get empty library stats
        response = client.get("/api/v1/library/stats", headers=headers)
        assert response.status_code == 200
        stats = response.json()
        assert stats["watchlist_count"] == 0
        assert stats["history_count"] == 0
        assert stats["total_watch_time"] == 0
        assert stats["completed_items"] == 0

        # Test 2: Add watchlist items and check stats
        response = client.post("/api/v1/library/watchlist", json=WATCHLIST_ITEM_DATA, headers=headers)
        assert response.status_code == 201

        response = client.post("/api/v1/library/watchlist", json=WATCHLIST_ITEM_DATA_2, headers=headers)
        assert response.status_code == 201

        # Test 3: Add history items and check stats
        response = client.post("/api/v1/library/history", json=HISTORY_ITEM_DATA, headers=headers)
        assert response.status_code == 201

        response = client.post("/api/v1/library/history", json=HISTORY_ITEM_DATA_2, headers=headers)
        assert response.status_code == 201

        # Test 4: Get updated library stats
        response = client.get("/api/v1/library/stats", headers=headers)
        assert response.status_code == 200
        stats = response.json()
        assert stats["watchlist_count"] == 2
        assert stats["history_count"] == 2
        assert stats["total_watch_time"] == 5400  # 1800 + 3600
        assert stats["completed_items"] == 1  # Only HISTORY_ITEM_DATA is completed

        # Test 5: Remove watchlist item and check stats
        response = client.delete(f"/api/v1/library/watchlist/media/{WATCHLIST_ITEM_DATA['media_id']}?media_type={WATCHLIST_ITEM_DATA['media_type']}", headers=headers)
        assert response.status_code == 204

        response = client.get("/api/v1/library/stats", headers=headers)
        assert response.status_code == 200
        stats = response.json()
        assert stats["watchlist_count"] == 1
        assert stats["history_count"] == 2

        # Clean up test data
        await session.execute("DELETE FROM users WHERE username = :username", {"username": TEST_USER_DATA["username"]})
        await session.commit()

@pytest.mark.asyncio
async def test_error_handling_and_edge_cases():
    """Comprehensive tests for error handling and edge cases"""
    async with AsyncSessionLocal() as session:
        # Clean up any existing test data
        await session.execute("DELETE FROM watchlist_items WHERE user_id IN (SELECT id FROM users WHERE username = :username)", {"username": TEST_USER_DATA["username"]})
        await session.execute("DELETE FROM viewing_history WHERE user_id IN (SELECT id FROM users WHERE username = :username)", {"username": TEST_USER_DATA["username"]})
        await session.execute("DELETE FROM users WHERE username = :username", {"username": TEST_USER_DATA["username"]})
        await session.commit()

        # Create test user
        user_data = UserCreate(**TEST_USER_DATA)
        created_user = await AuthService.create_user(session, user_data)

        # Get JWT token for authentication
        user = await AuthService.authenticate_user(session, TEST_USER_DATA["username"], TEST_USER_DATA["password"])
        if not user:
            pytest.fail("Failed to authenticate test user")

        # Create access token
        tokens = AuthService.create_tokens(user)
        access_token = tokens["access_token"]

        headers = {"Authorization": f"Bearer {access_token}"}

        # Test 1: Test invalid watchlist data (missing required fields)
        response = client.post("/api/v1/library/watchlist", json=INVALID_WATCHLIST_DATA, headers=headers)
        assert response.status_code == 422  # Unprocessable Entity

        # Test 2: Test invalid history data (invalid media_id type)
        response = client.post("/api/v1/library/history", json=INVALID_HISTORY_DATA, headers=headers)
        assert response.status_code == 422  # Unprocessable Entity

        # Test 3: Test authentication required
        no_auth_response = client.get("/api/v1/library/watchlist")
        assert no_auth_response.status_code == 401  # Unauthorized

        # Test 4: Test invalid token
        invalid_headers = {"Authorization": "Bearer invalid_token"}
        invalid_token_response = client.get("/api/v1/library/watchlist", headers=invalid_headers)
        assert invalid_token_response.status_code == 401  # Unauthorized

        # Test 5: Test non-existent endpoints
        response = client.get("/api/v1/library/nonexistent", headers=headers)
        assert response.status_code == 404

        # Test 6: Test invalid media types
        invalid_media_data = {
            "media_id": 12345,
            "media_type": "invalid_type",  # Invalid media type
            "title": "Invalid Media",
        }
        response = client.post("/api/v1/library/watchlist", json=invalid_media_data, headers=headers)
        assert response.status_code == 201  # Should still work, media_type validation is flexible

        # Clean up test data
        await session.execute("DELETE FROM users WHERE username = :username", {"username": TEST_USER_DATA["username"]})
        await session.commit()

@pytest.mark.asyncio
async def test_media_types_and_data_structures():
    """Comprehensive tests for different media types and data structures"""
    async with AsyncSessionLocal() as session:
        # Clean up any existing test data
        await session.execute("DELETE FROM watchlist_items WHERE user_id IN (SELECT id FROM users WHERE username = :username)", {"username": TEST_USER_DATA["username"]})
        await session.execute("DELETE FROM viewing_history WHERE user_id IN (SELECT id FROM users WHERE username = :username)", {"username": TEST_USER_DATA["username"]})
        await session.execute("DELETE FROM users WHERE username = :username", {"username": TEST_USER_DATA["username"]})
        await session.commit()

        # Create test user
        user_data = UserCreate(**TEST_USER_DATA)
        created_user = await AuthService.create_user(session, user_data)

        # Get JWT token for authentication
        user = await AuthService.authenticate_user(session, TEST_USER_DATA["username"], TEST_USER_DATA["password"])
        if not user:
            pytest.fail("Failed to authenticate test user")

        # Create access token
        tokens = AuthService.create_tokens(user)
        access_token = tokens["access_token"]

        headers = {"Authorization": f"Bearer {access_token}"}

        # Test different media types
        media_types_data = [
            {
                "media_id": 11111,
                "media_type": "movie",
                "title": "Action Movie",
                "poster_path": "/action.jpg",
                "overview": "Action movie",
                "release_date": "2023-01-01"
            },
            {
                "media_id": 22222,
                "media_type": "tv",
                "title": "Drama Series",
                "poster_path": "/drama.jpg",
                "overview": "Drama series",
                "release_date": "2023-01-01"
            },
            {
                "media_id": 33333,
                "media_type": "documentary",
                "title": "Nature Documentary",
                "poster_path": "/nature.jpg",
                "overview": "Nature documentary",
                "release_date": "2023-01-01"
            }
        ]

        # Test adding different media types to watchlist
        for media_data in media_types_data:
            response = client.post("/api/v1/library/watchlist", json=media_data, headers=headers)
            assert response.status_code == 201
            returned_data = response.json()
            assert returned_data["media_type"] == media_data["media_type"]

        # Test different media types in history with complex metadata
        history_types_data = [
            {
                "media_id": 44444,
                "media_type": "movie",
                "title": "Sci-Fi Movie",
                "poster_path": "/scifi.jpg",
                "overview": "Sci-Fi movie",
                "release_date": "2023-01-01",
                "duration_watched": 7200,
                "is_completed": True,
                "metadata": {"genre": "sci-fi", "rating": 8.5}
            },
            {
                "media_id": 55555,
                "media_type": "tv",
                "title": "Comedy Series",
                "poster_path": "/comedy.jpg",
                "overview": "Comedy series",
                "release_date": "2023-01-01",
                "duration_watched": 1200,
                "is_completed": False,
                "metadata": {"season": 2, "episode": 5, "show_id": 123}
            }
        ]

        # Test adding different media types to history
        for history_data in history_types_data:
            response = client.post("/api/v1/library/history", json=history_data, headers=headers)
            assert response.status_code == 201
            returned_data = response.json()
            assert returned_data["media_type"] == history_data["media_type"]
            assert returned_data["metadata"] == history_data["metadata"]

        # Test response structure completeness
        response = client.get("/api/v1/library/watchlist", headers=headers)
        assert response.status_code == 200
        items = response.json()
        assert len(items) == 3  # 3 media types

        for item in items:
            assert "id" in item
            assert "user_id" in item
            assert "media_id" in item
            assert "media_type" in item
            assert "title" in item
            assert "added_at" in item
            assert "created_at" in item
            assert "updated_at" in item

        # Test history response structure completeness
        response = client.get("/api/v1/library/history", headers=headers)
        assert response.status_code == 200
        history_items = response.json()
        assert len(history_items) == 2  # 2 history types

        for item in history_items:
            assert "id" in item
            assert "user_id" in item
            assert "media_id" in item
            assert "media_type" in item
            assert "title" in item
            assert "watched_at" in item
            assert "duration_watched" in item
            assert "is_completed" in item
            assert "metadata" in item
            assert "created_at" in item
            assert "updated_at" in item

        # Clean up test data
        await session.execute("DELETE FROM users WHERE username = :username", {"username": TEST_USER_DATA["username"]})
        await session.commit()

@pytest.mark.asyncio
async def test_invalid_media_ids_and_edge_cases():
    """Comprehensive tests for invalid/non-existent media IDs and edge cases"""
    async with AsyncSessionLocal() as session:
        # Clean up any existing test data
        await session.execute("DELETE FROM watchlist_items WHERE user_id IN (SELECT id FROM users WHERE username = :username)", {"username": TEST_USER_DATA["username"]})
        await session.execute("DELETE FROM viewing_history WHERE user_id IN (SELECT id FROM users WHERE username = :username)", {"username": TEST_USER_DATA["username"]})
        await session.execute("DELETE FROM users WHERE username = :username", {"username": TEST_USER_DATA["username"]})
        await session.commit()

        # Create test user
        user_data = UserCreate(**TEST_USER_DATA)
        created_user = await AuthService.create_user(session, user_data)

        # Get JWT token for authentication
        user = await AuthService.authenticate_user(session, TEST_USER_DATA["username"], TEST_USER_DATA["password"])
        if not user:
            pytest.fail("Failed to authenticate test user")

        # Create access token
        tokens = AuthService.create_tokens(user)
        access_token = tokens["access_token"]

        headers = {"Authorization": f"Bearer {access_token}"}

        # Test 1: Test with very large media IDs
        large_media_data = {
            "media_id": 999999999,
            "media_type": "movie",
            "title": "Large ID Movie",
            "poster_path": "/large.jpg",
            "overview": "Movie with large ID",
            "release_date": "2023-01-01"
        }

        response = client.post("/api/v1/library/watchlist", json=large_media_data, headers=headers)
        assert response.status_code == 201

        # Test 2: Test with zero media ID
        zero_media_data = {
            "media_id": 0,
            "media_type": "movie",
            "title": "Zero ID Movie",
            "poster_path": "/zero.jpg",
            "overview": "Movie with zero ID",
            "release_date": "2023-01-01"
        }

        response = client.post("/api/v1/library/watchlist", json=zero_media_data, headers=headers)
        assert response.status_code == 201

        # Test 3: Test with negative media ID (should work as it's just an integer)
        negative_media_data = {
            "media_id": -1,
            "media_type": "movie",
            "title": "Negative ID Movie",
            "poster_path": "/negative.jpg",
            "overview": "Movie with negative ID",
            "release_date": "2023-01-01"
        }

        response = client.post("/api/v1/library/watchlist", json=negative_media_data, headers=headers)
        assert response.status_code == 201

        # Test 4: Test with very long strings
        long_string_data = {
            "media_id": 12345,
            "media_type": "movie",
            "title": "A" * 255,  # Max length for title
            "poster_path": "/path/" + "x" * 255,  # Max length for poster_path
            "overview": "O" * 1000,  # Max length for overview
            "release_date": "2023-01-01"
        }

        response = client.post("/api/v1/library/watchlist", json=long_string_data, headers=headers)
        assert response.status_code == 201

        # Test 5: Test with empty optional fields
        minimal_data = {
            "media_id": 67890,
            "media_type": "movie",
            "title": "Minimal Movie",
            # poster_path, overview, release_date are optional
        }

        response = client.post("/api/v1/library/watchlist", json=minimal_data, headers=headers)
        assert response.status_code == 201

        # Test 6: Test with null/None values in optional fields
        null_data = {
            "media_id": 78901,
            "media_type": "movie",
            "title": "Null Values Movie",
            "poster_path": None,
            "overview": None,
            "release_date": None
        }

        response = client.post("/api/v1/library/watchlist", json=null_data, headers=headers)
        assert response.status_code == 201

        # Clean up test data
        await session.execute("DELETE FROM users WHERE username = :username", {"username": TEST_USER_DATA["username"]})
        await session.commit()

@pytest.mark.asyncio
async def test_data_integrity_and_consistency():
    """Comprehensive tests for data integrity and consistency"""
    async with AsyncSessionLocal() as session:
        # Clean up any existing test data
        await session.execute("DELETE FROM watchlist_items WHERE user_id IN (SELECT id FROM users WHERE username = :username)", {"username": TEST_USER_DATA["username"]})
        await session.execute("DELETE FROM viewing_history WHERE user_id IN (SELECT id FROM users WHERE username = :username)", {"username": TEST_USER_DATA["username"]})
        await session.execute("DELETE FROM users WHERE username = :username", {"username": TEST_USER_DATA["username"]})
        await session.commit()

        # Create test user
        user_data = UserCreate(**TEST_USER_DATA)
        created_user = await AuthService.create_user(session, user_data)

        # Get JWT token for authentication
        user = await AuthService.authenticate_user(session, TEST_USER_DATA["username"], TEST_USER_DATA["password"])
        if not user:
            pytest.fail("Failed to authenticate test user")

        # Create access token
        tokens = AuthService.create_tokens(user)
        access_token = tokens["access_token"]

        headers = {"Authorization": f"Bearer {access_token}"}

        # Test 1: Add item to watchlist
        response = client.post("/api/v1/library/watchlist", json=WATCHLIST_ITEM_DATA, headers=headers)
        assert response.status_code == 201
        watchlist_item = response.json()
        original_item_id = watchlist_item["id"]

        # Test 2: Verify item persists in database
        response = client.get("/api/v1/library/watchlist", headers=headers)
        assert response.status_code == 200
        items = response.json()
        assert len(items) == 1
        assert items[0]["id"] == original_item_id
        assert items[0]["media_id"] == WATCHLIST_ITEM_DATA["media_id"]

        # Test 3: Add item to history
        response = client.post("/api/v1/library/history", json=HISTORY_ITEM_DATA, headers=headers)
        assert response.status_code == 201
        history_item = response.json()
        original_history_id = history_item["id"]

        # Test 4: Verify history item persists in database
        response = client.get("/api/v1/library/history", headers=headers)
        assert response.status_code == 200
        history_items = response.json()
        assert len(history_items) == 1
        assert history_items[0]["id"] == original_history_id
        assert history_items[0]["media_id"] == HISTORY_ITEM_DATA["media_id"]

        # Test 5: Test duplicate prevention and updating
        # Add same watchlist item again - should update, not duplicate
        response = client.post("/api/v1/library/watchlist", json=WATCHLIST_ITEM_DATA, headers=headers)
        assert response.status_code == 201
        response = client.get("/api/v1/library/watchlist", headers=headers)
        assert response.status_code == 200
        assert len(response.json()) == 1  # Should still be 1 item

        # Test 6: Test history update behavior
        # Add same history item again - should update, not duplicate
        response = client.post("/api/v1/library/history", json=HISTORY_ITEM_DATA, headers=headers)
        assert response.status_code == 201
        response = client.get("/api/v1/library/history", headers=headers)
        assert response.status_code == 200
        assert len(response.json()) == 1  # Should still be 1 item

        # Test 7: Test stats consistency
        response = client.get("/api/v1/library/stats", headers=headers)
        assert response.status_code == 200
        stats = response.json()
        assert stats["watchlist_count"] == 1
        assert stats["history_count"] == 1
        assert stats["completed_items"] == 1  # HISTORY_ITEM_DATA has is_completed=True

        # Test 8: Test data removal consistency
        # Remove watchlist item
        response = client.delete(f"/api/v1/library/watchlist/{original_item_id}", headers=headers)
        assert response.status_code == 204

        # Verify stats updated
        response = client.get("/api/v1/library/stats", headers=headers)
        assert response.status_code == 200
        stats = response.json()
        assert stats["watchlist_count"] == 0
        assert stats["history_count"] == 1  # History should remain

        # Clean up test data
        await session.execute("DELETE FROM users WHERE username = :username", {"username": TEST_USER_DATA["username"]})
        await session.commit()

if __name__ == "__main__":
    import asyncio
    asyncio.run(test_watchlist_endpoints_comprehensive())
    asyncio.run(test_viewing_history_endpoints_comprehensive())
    asyncio.run(test_library_stats_endpoints_comprehensive())
    asyncio.run(test_error_handling_and_edge_cases())
    asyncio.run(test_media_types_and_data_structures())
    asyncio.run(test_invalid_media_ids_and_edge_cases())
    asyncio.run(test_data_integrity_and_consistency())
    print("All comprehensive library endpoint tests passed!")