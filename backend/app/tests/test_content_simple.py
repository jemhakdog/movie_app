import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from app.main import app

client = TestClient(app)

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

def test_content_endpoints_structure():
    """Test that content endpoints have correct structure"""
    # Test all content discovery endpoints exist
    endpoints = [
        "/api/v1/content/discovery/trending",
        "/api/v1/content/discovery/movies/popular",
        "/api/v1/content/discovery/movies/top-rated",
        "/api/v1/content/discovery/movies/upcoming",
        "/api/v1/content/discovery/tv/popular",
        "/api/v1/content/discovery/anime/popular",
        "/api/v1/content/discovery/genres"
    ]

    for endpoint in endpoints:
        response = client.get(endpoint)
        # Should return 401 (unauthorized) but endpoint should exist
        assert response.status_code == 401

def test_content_endpoints_query_parameters():
    """Test that content endpoints accept query parameters"""
    # Test trending endpoint with query parameters
    response = client.get("/api/v1/content/discovery/trending?media_type=movie&time_window=week&page=2")
    assert response.status_code == 401  # Unauthorized but parameters accepted

    # Test popular movies with pagination
    response = client.get("/api/v1/content/discovery/movies/popular?page=2")
    assert response.status_code == 401

    # Test popular TV with region filter
    response = client.get("/api/v1/content/discovery/tv/popular?region=KR&page=2")
    assert response.status_code == 401

    # Test genres with media type
    response = client.get("/api/v1/content/discovery/genres?media_type=tv")
    assert response.status_code == 401

@patch('app.core.security.get_current_user')
@patch('app.services.tmdb_service.tmdb_service')
def test_content_endpoints_mock_success(mock_tmdb_service, mock_get_current_user):
    """Test content endpoints with mocked TMDB service"""
    # Mock the current user
    mock_get_current_user.return_value = {"username": "testuser", "is_active": True}
    # Set up mock responses
    mock_tmdb_service.get_trending.return_value = {
        "results": [{"id": 1, "title": "Test Movie", "media_type": "movie"}],
        "page": 1,
        "total_pages": 1,
        "total_results": 1
    }

    mock_tmdb_service.get_popular_movies.return_value = {
        "results": [{"id": 1, "title": "Popular Movie"}],
        "page": 1,
        "total_pages": 1,
        "total_results": 1
    }

    mock_tmdb_service.get_top_rated_movies.return_value = {
        "results": [{"id": 1, "title": "Top Movie", "vote_average": 8.5}],
        "page": 1,
        "total_pages": 1,
        "total_results": 1
    }

    mock_tmdb_service.get_upcoming_movies.return_value = {
        "results": [{"id": 1, "title": "Upcoming Movie", "release_date": "2023-12-15"}],
        "page": 1,
        "total_pages": 1,
        "total_results": 1
    }

    mock_tmdb_service.get_popular_tv.return_value = {
        "results": [{"id": 1, "name": "Popular Show"}],
        "page": 1,
        "total_pages": 1,
        "total_results": 1
    }

    mock_tmdb_service.get_popular_anime.return_value = {
        "results": [{"id": 1, "name": "Anime", "genre_ids": [16], "original_language": "ja"}],
        "page": 1,
        "total_pages": 1,
        "total_results": 1
    }

    mock_tmdb_service.get_genres.return_value = {
        "genres": [{"id": 28, "name": "Action"}, {"id": 12, "name": "Adventure"}]
    }

    # Test trending endpoint
    response = client.get("/api/v1/content/discovery/trending")
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert len(data["results"]) == 1
    assert data["page"] == 1

    # Test popular movies endpoint
    response = client.get("/api/v1/content/discovery/movies/popular")
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert len(data["results"]) == 1

    # Test top rated movies endpoint
    response = client.get("/api/v1/content/discovery/movies/top-rated")
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert data["results"][0]["vote_average"] >= 8.0

    # Test upcoming movies endpoint
    response = client.get("/api/v1/content/discovery/movies/upcoming")
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert "release_date" in data["results"][0]

    # Test popular TV endpoint
    response = client.get("/api/v1/content/discovery/tv/popular")
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert len(data["results"]) == 1

    # Test popular anime endpoint
    response = client.get("/api/v1/content/discovery/anime/popular")
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert data["results"][0]["original_language"] == "ja"
    assert 16 in data["results"][0]["genre_ids"]

    # Test genres endpoint
    response = client.get("/api/v1/content/discovery/genres")
    assert response.status_code == 200
    data = response.json()
    assert "genres" in data
    assert len(data["genres"]) == 2