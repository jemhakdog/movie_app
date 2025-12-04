import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db
from app.models.user import User
from app.core.security import get_password_hash
from app.config import settings
from unittest.mock import patch, MagicMock
import json

# Test database setup
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

engine = create_async_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

async def override_get_db():
    async with TestingSessionLocal() as session:
        yield session

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture(scope="module", autouse=True)
async def setup_test_database():
    """Set up test database"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest.fixture
async def test_user():
    """Create a test user"""
    async with TestingSessionLocal() as db:
        hashed_password = get_password_hash("testpassword123")
        user = User(
            username="testuser",
            email="test@example.com",
            hashed_password=hashed_password,
            full_name="Test User",
            is_active=True,
            is_superuser=False
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user

@pytest.fixture
def mock_tmdb_service():
    """Mock TMDB service for testing"""
    with patch('app.services.tmdb_service.tmdb_service') as mock_service:
        # Set up mock responses for all TMDB methods
        mock_service.get_trending.return_value = {
            "results": [
                {"id": 1, "title": "Trending Movie 1", "media_type": "movie"},
                {"id": 2, "title": "Trending Show 1", "media_type": "tv"}
            ],
            "page": 1,
            "total_pages": 1,
            "total_results": 2
        }

        mock_service.get_popular_movies.return_value = {
            "results": [
                {"id": 1, "title": "Popular Movie 1"},
                {"id": 2, "title": "Popular Movie 2"}
            ],
            "page": 1,
            "total_pages": 1,
            "total_results": 2
        }

        mock_service.get_top_rated_movies.return_value = {
            "results": [
                {"id": 1, "title": "Top Rated Movie 1", "vote_average": 8.5},
                {"id": 2, "title": "Top Rated Movie 2", "vote_average": 8.3}
            ],
            "page": 1,
            "total_pages": 1,
            "total_results": 2
        }

        mock_service.get_upcoming_movies.return_value = {
            "results": [
                {"id": 1, "title": "Upcoming Movie 1", "release_date": "2023-12-15"},
                {"id": 2, "title": "Upcoming Movie 2", "release_date": "2023-12-20"}
            ],
            "page": 1,
            "total_pages": 1,
            "total_results": 2
        }

        mock_service.get_popular_tv.return_value = {
            "results": [
                {"id": 1, "name": "Popular Show 1", "origin_country": ["US"]},
                {"id": 2, "name": "Popular Show 2", "origin_country": ["KR"]}
            ],
            "page": 1,
            "total_pages": 1,
            "total_results": 2
        }

        mock_service.get_popular_anime.return_value = {
            "results": [
                {"id": 1, "name": "Anime 1", "genre_ids": [16], "original_language": "ja"},
                {"id": 2, "name": "Anime 2", "genre_ids": [16], "original_language": "ja"}
            ],
            "page": 1,
            "total_pages": 1,
            "total_results": 2
        }

        mock_service.get_genres.return_value = {
            "genres": [
                {"id": 28, "name": "Action"},
                {"id": 12, "name": "Adventure"},
                {"id": 16, "name": "Animation"}
            ]
        }

        yield mock_service

def test_get_trending_content(test_user, mock_tmdb_service):
    """Test getting trending content"""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpassword123"
        }
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    # Test trending endpoint
    response = client.get(
        "/api/v1/content/discovery/trending",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert len(data["results"]) == 2
    assert data["page"] == 1

def test_get_popular_movies(test_user, mock_tmdb_service):
    """Test getting popular movies"""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpassword123"
        }
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    # Test popular movies endpoint
    response = client.get(
        "/api/v1/content/discovery/movies/popular",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert len(data["results"]) == 2
    assert data["results"][0]["title"] == "Popular Movie 1"

def test_get_top_rated_movies(test_user, mock_tmdb_service):
    """Test getting top rated movies"""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpassword123"
        }
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    # Test top rated movies endpoint
    response = client.get(
        "/api/v1/content/discovery/movies/top-rated",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert len(data["results"]) == 2
    assert data["results"][0]["vote_average"] >= 8.0

def test_get_upcoming_movies(test_user, mock_tmdb_service):
    """Test getting upcoming movies"""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpassword123"
        }
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    # Test upcoming movies endpoint
    response = client.get(
        "/api/v1/content/discovery/movies/upcoming",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert len(data["results"]) == 2
    assert "release_date" in data["results"][0]

def test_get_popular_tv(test_user, mock_tmdb_service):
    """Test getting popular TV shows"""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpassword123"
        }
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    # Test popular TV endpoint
    response = client.get(
        "/api/v1/content/discovery/tv/popular",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert len(data["results"]) == 2
    assert data["results"][0]["name"] == "Popular Show 1"

def test_get_popular_tv_with_region(test_user, mock_tmdb_service):
    """Test getting popular TV shows with region filtering"""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpassword123"
        }
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    # Test popular TV endpoint with region filter
    response = client.get(
        "/api/v1/content/discovery/tv/popular?region=KR",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    # The mock should return all shows, but in real implementation it would filter
    assert len(data["results"]) >= 1

def test_get_popular_anime(test_user, mock_tmdb_service):
    """Test getting popular anime"""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpassword123"
        }
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    # Test popular anime endpoint
    response = client.get(
        "/api/v1/content/discovery/anime/popular",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert len(data["results"]) == 2
    assert data["results"][0]["original_language"] == "ja"
    assert 16 in data["results"][0]["genre_ids"]

def test_get_genres(test_user, mock_tmdb_service):
    """Test getting genres"""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpassword123"
        }
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    # Test genres endpoint for movies
    response = client.get(
        "/api/v1/content/discovery/genres?media_type=movie",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "genres" in data
    assert len(data["genres"]) == 3
    assert any(genre["name"] == "Animation" for genre in data["genres"])

def test_get_genres_tv(test_user, mock_tmdb_service):
    """Test getting genres for TV shows"""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpassword123"
        }
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    # Test genres endpoint for TV shows
    response = client.get(
        "/api/v1/content/discovery/genres?media_type=tv",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "genres" in data
    assert len(data["genres"]) == 3

def test_get_trending_content_with_media_type(test_user, mock_tmdb_service):
    """Test getting trending content with specific media type"""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpassword123"
        }
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    # Test trending endpoint with movie media type
    response = client.get(
        "/api/v1/content/discovery/trending?media_type=movie",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert data["page"] == 1

def test_get_trending_content_with_time_window(test_user, mock_tmdb_service):
    """Test getting trending content with different time window"""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpassword123"
        }
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    # Test trending endpoint with week time window
    response = client.get(
        "/api/v1/content/discovery/trending?time_window=week",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert data["page"] == 1

def test_get_trending_content_pagination(test_user, mock_tmdb_service):
    """Test getting trending content with pagination"""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpassword123"
        }
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    # Test trending endpoint with page 2
    response = client.get(
        "/api/v1/content/discovery/trending?page=2",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert data["page"] == 2

def test_get_popular_movies_pagination(test_user, mock_tmdb_service):
    """Test getting popular movies with pagination"""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpassword123"
        }
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    # Test popular movies endpoint with page 2
    response = client.get(
        "/api/v1/content/discovery/movies/popular?page=2",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert data["page"] == 2

def test_get_top_rated_movies_pagination(test_user, mock_tmdb_service):
    """Test getting top rated movies with pagination"""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpassword123"
        }
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    # Test top rated movies endpoint with page 2
    response = client.get(
        "/api/v1/content/discovery/movies/top-rated?page=2",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert data["page"] == 2

def test_get_upcoming_movies_pagination(test_user, mock_tmdb_service):
    """Test getting upcoming movies with pagination"""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpassword123"
        }
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    # Test upcoming movies endpoint with page 2
    response = client.get(
        "/api/v1/content/discovery/movies/upcoming?page=2",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert data["page"] == 2

def test_get_popular_tv_pagination(test_user, mock_tmdb_service):
    """Test getting popular TV shows with pagination"""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpassword123"
        }
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    # Test popular TV endpoint with page 2
    response = client.get(
        "/api/v1/content/discovery/tv/popular?page=2",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert data["page"] == 2

def test_get_popular_anime_pagination(test_user, mock_tmdb_service):
    """Test getting popular anime with pagination"""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpassword123"
        }
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    # Test popular anime endpoint with page 2
    response = client.get(
        "/api/v1/content/discovery/anime/popular?page=2",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert data["page"] == 2

def test_content_endpoints_error_handling(test_user, mock_tmdb_service):
    """Test error handling for content endpoints"""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpassword123"
        }
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    # Mock TMDB service to raise an exception
    mock_tmdb_service.get_trending.side_effect = Exception("TMDB API error")

    # Test error handling for trending endpoint
    response = client.get(
        "/api/v1/content/discovery/trending",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 500
    assert "Failed to fetch trending content" in response.json()["detail"]

    # Reset the mock
    mock_tmdb_service.get_trending.side_effect = None

def test_content_endpoints_invalid_parameters(test_user, mock_tmdb_service):
    """Test content endpoints with invalid parameters"""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpassword123"
        }
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    # Test trending endpoint with invalid page parameter
    response = client.get(
        "/api/v1/content/discovery/trending?page=0",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 422  # Unprocessable Entity

    # Test trending endpoint with invalid media type
    response = client.get(
        "/api/v1/content/discovery/trending?media_type=invalid",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200  # Should still work, just pass through to TMDB

def test_content_endpoints_edge_cases(test_user, mock_tmdb_service):
    """Test content endpoints edge cases"""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpassword123"
        }
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    # Test trending endpoint with maximum page number
    response = client.get(
        "/api/v1/content/discovery/trending?page=1000",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert data["page"] == 1000

    # Test genres endpoint with empty results (mock should still return data)
    response = client.get(
        "/api/v1/content/discovery/genres?media_type=movie",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "genres" in data

def test_content_endpoints_unauthorized():
    """Test that content endpoints require authentication"""
    # Test without authentication
    response = client.get("/api/v1/content/discovery/trending")
    assert response.status_code == 401

    # Test with invalid token
    response = client.get(
        "/api/v1/content/discovery/trending",
        headers={"Authorization": "Bearer invalidtoken"}
    )
    assert response.status_code == 401

def test_content_endpoints_authorization(test_user):
    """Test that content endpoints work with valid authorization"""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpassword123"
        }
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    # Test that authenticated user can access content endpoints
    response = client.get(
        "/api/v1/content/discovery/trending",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200