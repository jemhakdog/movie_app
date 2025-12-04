import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.services.tmdb_service import TMDBService
from unittest.mock import patch, MagicMock
from app.schemas.user import UserRead
from app.core.exceptions import TMDBException
from app.core.security import get_current_user
from datetime import datetime

client = TestClient(app)

# Mock user for authentication
mock_user = UserRead(
    id=1,
    username="testuser",
    email="test@example.com",
    is_active=True,
    is_superuser=False,
    created_at=datetime.now(),
    updated_at=datetime.now(),
    full_name="Test User"
)

def get_mock_current_user():
    return mock_user

@pytest.fixture
def mock_tmdb_service():
    # Override the get_current_user dependency
    app.dependency_overrides[get_current_user] = lambda: mock_user
    yield
    # Clean up
    app.dependency_overrides.clear()

def test_get_movie_details_endpoint_success(mock_tmdb_service):
    """Test successful movie details endpoint with complete response structure"""
    # Mock the TMDB service response
    mock_response = {
        "details": {
            "id": 123,
            "title": "Test Movie",
            "overview": "This is a test movie",
            "poster_path": "/test.jpg",
            "release_date": "2023-01-01",
            "vote_average": 7.5,
            "genres": [{"id": 1, "name": "Action"}]
        },
        "cast": [
            {"name": "Actor 1", "character": "Character 1", "profile_path": "/actor1.jpg"},
            {"name": "Actor 2", "character": "Character 2", "profile_path": "/actor2.jpg"}
        ],
        "similar_movies": [
            {"id": 124, "title": "Similar Movie 1", "poster_path": "/similar1.jpg"},
            {"id": 125, "title": "Similar Movie 2", "poster_path": "/similar2.jpg"}
        ]
    }

    with patch.object(TMDBService, 'get_movie_details', return_value=mock_response):
        response = client.get("/api/v1/media/movies/123")

        assert response.status_code == 200
        data = response.json()
        assert "details" in data
        assert "cast" in data
        assert "similar_movies" in data
        assert data["details"]["title"] == "Test Movie"
        assert data["details"]["id"] == 123
        assert len(data["cast"]) == 2
        assert len(data["similar_movies"]) == 2

def test_get_movie_details_endpoint_minimal_response(mock_tmdb_service):
    """Test movie details endpoint with minimal response data"""
    mock_response = {
        "details": {
            "id": 456,
            "title": "Minimal Movie",
            "overview": "Minimal overview"
        },
        "cast": [],
        "similar_movies": []
    }

    with patch.object(TMDBService, 'get_movie_details', return_value=mock_response):
        response = client.get("/api/v1/media/movies/456")

        assert response.status_code == 200
        data = response.json()
        assert data["details"]["title"] == "Minimal Movie"
        assert data["details"]["id"] == 456
        assert len(data["cast"]) == 0
        assert len(data["similar_movies"]) == 0

def test_get_movie_details_endpoint_tmdb_exception(mock_tmdb_service):
    """Test movie details endpoint with TMDBException"""
    with patch.object(TMDBService, 'get_movie_details', side_effect=TMDBException("TMDB API error", 404)):
        response = client.get("/api/v1/media/movies/999")

        assert response.status_code == 404
        data = response.json()
        assert "detail" in data
        assert "TMDB API error" in data["detail"]

def test_get_movie_details_endpoint_generic_exception(mock_tmdb_service):
    """Test movie details endpoint with generic exception"""
    with patch.object(TMDBService, 'get_movie_details', side_effect=Exception("Generic error")):
        response = client.get("/api/v1/media/movies/999")

        assert response.status_code == 500
        data = response.json()
        assert "detail" in data
        assert "Failed to fetch movie details" in data["detail"]

def test_get_movie_details_endpoint_invalid_id_format(mock_tmdb_service):
    """Test movie details endpoint with invalid ID format"""
    response = client.get("/api/v1/media/movies/abc")
    assert response.status_code == 422  # Unprocessable Entity

def test_get_movie_details_endpoint_negative_id(mock_tmdb_service):
    """Test movie details endpoint with negative ID"""
    with patch.object(TMDBService, 'get_movie_details', side_effect=TMDBException("Invalid movie ID", 400)):
        response = client.get("/api/v1/media/movies/-1")
        assert response.status_code == 400

def test_get_tv_show_details_endpoint_success(mock_tmdb_service):
    """Test successful TV show details endpoint with complete response"""
    mock_response = {
        "id": 456,
        "name": "Test TV Show",
        "overview": "This is a test TV show",
        "poster_path": "/test.jpg",
        "first_air_date": "2023-01-01",
        "vote_average": 8.2,
        "genres": [{"id": 2, "name": "Drama"}],
        "seasons": [
            {"season_number": 1, "episode_count": 10},
            {"season_number": 2, "episode_count": 12}
        ]
    }

    with patch.object(TMDBService, 'get_tv_show_details', return_value=mock_response):
        response = client.get("/api/v1/media/tv/456")

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Test TV Show"
        assert data["id"] == 456
        assert "seasons" in data
        assert len(data["seasons"]) == 2

def test_get_tv_show_details_endpoint_minimal_response(mock_tmdb_service):
    """Test TV show details endpoint with minimal response data"""
    mock_response = {
        "id": 789,
        "name": "Minimal TV Show",
        "overview": "Minimal overview"
    }

    with patch.object(TMDBService, 'get_tv_show_details', return_value=mock_response):
        response = client.get("/api/v1/media/tv/789")

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Minimal TV Show"
        assert data["id"] == 789

def test_get_tv_show_details_endpoint_tmdb_exception(mock_tmdb_service):
    """Test TV show details endpoint with TMDBException"""
    with patch.object(TMDBService, 'get_tv_show_details', side_effect=TMDBException("TV show not found", 404)):
        response = client.get("/api/v1/media/tv/999")

        assert response.status_code == 404
        data = response.json()
        assert "detail" in data
        assert "TV show not found" in data["detail"]

def test_get_tv_show_details_endpoint_generic_exception(mock_tmdb_service):
    """Test TV show details endpoint with generic exception"""
    with patch.object(TMDBService, 'get_tv_show_details', side_effect=Exception("Database error")):
        response = client.get("/api/v1/media/tv/999")

        assert response.status_code == 500
        data = response.json()
        assert "detail" in data
        assert "Failed to fetch TV show details" in data["detail"]

def test_get_tv_show_details_endpoint_invalid_id_format(mock_tmdb_service):
    """Test TV show details endpoint with invalid ID format"""
    response = client.get("/api/v1/media/tv/xyz")
    assert response.status_code == 422  # Unprocessable Entity

def test_get_season_details_endpoint_success(mock_tmdb_service):
    """Test successful season details endpoint with complete response"""
    mock_response = {
        "id": 789,
        "name": "Season 1",
        "overview": "This is season 1",
        "poster_path": "/season1.jpg",
        "episodes": [
            {"episode_number": 1, "name": "Episode 1", "overview": "First episode"},
            {"episode_number": 2, "name": "Episode 2", "overview": "Second episode"}
        ],
        "season_number": 1
    }

    with patch.object(TMDBService, 'get_season_details', return_value=mock_response):
        response = client.get("/api/v1/media/tv/456/seasons/1")

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Season 1"
        assert "episodes" in data
        assert len(data["episodes"]) == 2
        assert data["episodes"][0]["name"] == "Episode 1"

def test_get_season_details_endpoint_minimal_response(mock_tmdb_service):
    """Test season details endpoint with minimal response data"""
    mock_response = {
        "id": 101,
        "name": "Minimal Season",
        "episodes": []
    }

    with patch.object(TMDBService, 'get_season_details', return_value=mock_response):
        response = client.get("/api/v1/media/tv/456/seasons/2")

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Minimal Season"
        assert len(data["episodes"]) == 0

def test_get_season_details_endpoint_tmdb_exception(mock_tmdb_service):
    """Test season details endpoint with TMDBException"""
    with patch.object(TMDBService, 'get_season_details', side_effect=TMDBException("Season not found", 404)):
        response = client.get("/api/v1/media/tv/456/seasons/99")

        assert response.status_code == 404
        data = response.json()
        assert "detail" in data
        assert "Season not found" in data["detail"]

def test_get_season_details_endpoint_generic_exception(mock_tmdb_service):
    """Test season details endpoint with generic exception"""
    with patch.object(TMDBService, 'get_season_details', side_effect=Exception("Network error")):
        response = client.get("/api/v1/media/tv/456/seasons/99")

        assert response.status_code == 500
        data = response.json()
        assert "detail" in data
        assert "Failed to fetch season details" in data["detail"]

def test_get_season_details_endpoint_invalid_tv_id_format(mock_tmdb_service):
    """Test season details endpoint with invalid TV ID format"""
    response = client.get("/api/v1/media/tv/abc/seasons/1")
    assert response.status_code == 422  # Unprocessable Entity

def test_get_season_details_endpoint_invalid_season_number_format(mock_tmdb_service):
    """Test season details endpoint with invalid season number format"""
    response = client.get("/api/v1/media/tv/456/seasons/zero")
    assert response.status_code == 422  # Unprocessable Entity

def test_get_season_details_endpoint_negative_season_number(mock_tmdb_service):
    """Test season details endpoint with negative season number"""
    with patch.object(TMDBService, 'get_season_details', side_effect=TMDBException("Invalid season number", 400)):
        response = client.get("/api/v1/media/tv/456/seasons/-1")
        assert response.status_code == 400

def test_media_endpoints_error_handling_comprehensive(mock_tmdb_service):
    """Comprehensive test of error handling for all media endpoints"""
    error_scenarios = [
        {
            "endpoint": "/api/v1/media/movies/999",
            "method": "get_movie_details",
            "exception": TMDBException("Movie not found", 404),
            "expected_status": 404
        },
        {
            "endpoint": "/api/v1/media/movies/999",
            "method": "get_movie_details",
            "exception": TMDBException("Rate limited", 429),
            "expected_status": 429
        },
        {
            "endpoint": "/api/v1/media/tv/999",
            "method": "get_tv_show_details",
            "exception": Exception("Network timeout"),
            "expected_status": 500
        },
        {
            "endpoint": "/api/v1/media/tv/456/seasons/99",
            "method": "get_season_details",
            "exception": TMDBException("Season not available", 403),
            "expected_status": 403
        }
    ]

    for scenario in error_scenarios:
        with patch.object(TMDBService, scenario["method"], side_effect=scenario["exception"]):
            response = client.get(scenario["endpoint"])
            assert response.status_code == scenario["expected_status"]
            data = response.json()
            assert "detail" in data

def test_media_endpoints_response_structure_validation(mock_tmdb_service):
    """Test that all media endpoints return consistent response structures"""
    movie_response = {
        "details": {
            "id": 123,
            "title": "Structure Test Movie",
            "overview": "Testing response structure"
        },
        "cast": [{"name": "Test Actor"}],
        "similar_movies": [{"id": 124, "title": "Similar"}]
    }

    tv_response = {
        "id": 456,
        "name": "Structure Test TV",
        "overview": "Testing TV response structure"
    }

    season_response = {
        "id": 789,
        "name": "Structure Test Season",
        "episodes": [{"episode_number": 1, "name": "Test Episode"}]
    }

    with patch.object(TMDBService, 'get_movie_details', return_value=movie_response):
        movie_resp = client.get("/api/v1/media/movies/123")
        assert movie_resp.status_code == 200
        movie_data = movie_resp.json()
        assert isinstance(movie_data, dict)
        assert "details" in movie_data

    with patch.object(TMDBService, 'get_tv_show_details', return_value=tv_response):
        tv_resp = client.get("/api/v1/media/tv/456")
        assert tv_resp.status_code == 200
        tv_data = tv_resp.json()
        assert isinstance(tv_data, dict)
        assert "name" in tv_data

    with patch.object(TMDBService, 'get_season_details', return_value=season_response):
        season_resp = client.get("/api/v1/media/tv/456/seasons/1")
        assert season_resp.status_code == 200
        season_data = season_resp.json()
        assert isinstance(season_data, dict)
        assert "episodes" in season_data

def test_media_endpoints_various_media_ids(mock_tmdb_service):
    """Test media endpoints with various valid media ID formats"""
    test_cases = [
        {"movie_id": 1, "expected_id": 1},
        {"movie_id": 999999, "expected_id": 999999},
        {"tv_id": 1000, "expected_id": 1000},
        {"season_number": 1, "expected_season": 1},
        {"season_number": 15, "expected_season": 15}
    ]

    for case in test_cases:
        if "movie_id" in case:
            mock_response = {
                "details": {"id": case["expected_id"], "title": f"Movie {case['expected_id']}"},
                "cast": [],
                "similar_movies": []
            }
            with patch.object(TMDBService, 'get_movie_details', return_value=mock_response):
                response = client.get(f"/api/v1/media/movies/{case['movie_id']}")
                assert response.status_code == 200
                data = response.json()
                assert data["details"]["id"] == case["expected_id"]

        elif "tv_id" in case:
            mock_response = {"id": case["expected_id"], "name": f"TV Show {case['expected_id']}"}
            with patch.object(TMDBService, 'get_tv_show_details', return_value=mock_response):
                response = client.get(f"/api/v1/media/tv/{case['tv_id']}")
                assert response.status_code == 200
                data = response.json()
                assert data["id"] == case["expected_id"]

        elif "season_number" in case:
            mock_response = {"id": 100, "name": f"Season {case['expected_season']}", "episodes": []}
            with patch.object(TMDBService, 'get_season_details', return_value=mock_response):
                response = client.get(f"/api/v1/media/tv/456/seasons/{case['season_number']}")
                assert response.status_code == 200
                data = response.json()
                assert data["name"] == f"Season {case['expected_season']}"

def test_media_endpoints_invalid_media_ids(mock_tmdb_service):
    """Test media endpoints with invalid or non-existent media IDs"""
    invalid_cases = [
        {"endpoint": "/api/v1/media/movies/0", "method": "get_movie_details"},
        {"endpoint": "/api/v1/media/tv/0", "method": "get_tv_show_details"},
        {"endpoint": "/api/v1/media/tv/456/seasons/0", "method": "get_season_details"}
    ]

    for case in invalid_cases:
        with patch.object(TMDBService, case["method"], side_effect=TMDBException("Invalid ID", 404)):
            response = client.get(case["endpoint"])
            assert response.status_code == 404

def test_media_endpoints_data_completeness(mock_tmdb_service):
    """Test that media endpoints return complete data with all expected fields"""
    # Test movie details completeness
    complete_movie_response = {
        "details": {
            "id": 123,
            "title": "Complete Movie",
            "overview": "Complete overview",
            "poster_path": "/poster.jpg",
            "backdrop_path": "/backdrop.jpg",
            "release_date": "2023-01-01",
            "vote_average": 8.5,
            "vote_count": 1000,
            "runtime": 120,
            "genres": [{"id": 1, "name": "Action"}],
            "production_companies": [{"id": 1, "name": "Studio"}],
            "production_countries": [{"iso_3166_1": "US", "name": "United States"}]
        },
        "cast": [
            {"name": "Actor 1", "character": "Hero", "profile_path": "/actor1.jpg", "order": 0},
            {"name": "Actor 2", "character": "Villain", "profile_path": "/actor2.jpg", "order": 1}
        ],
        "similar_movies": [
            {"id": 124, "title": "Similar 1", "poster_path": "/similar1.jpg", "vote_average": 7.8},
            {"id": 125, "title": "Similar 2", "poster_path": "/similar2.jpg", "vote_average": 8.1}
        ]
    }

    with patch.object(TMDBService, 'get_movie_details', return_value=complete_movie_response):
        response = client.get("/api/v1/media/movies/123")
        assert response.status_code == 200
        data = response.json()

        # Verify all expected fields are present
        details = data["details"]
        assert "id" in details
        assert "title" in details
        assert "overview" in details
        assert "poster_path" in details
        assert "release_date" in details
        assert "vote_average" in details
        assert "genres" in details

        # Verify cast structure
        assert len(data["cast"]) == 2
        for actor in data["cast"]:
            assert "name" in actor
            assert "character" in actor
            assert "profile_path" in actor

        # Verify similar movies structure
        assert len(data["similar_movies"]) == 2
        for movie in data["similar_movies"]:
            assert "id" in movie
            assert "title" in movie
            assert "poster_path" in movie

def test_media_endpoints_edge_cases(mock_tmdb_service):
    """Test edge cases for media endpoints"""
    # Test with very large IDs
    with patch.object(TMDBService, 'get_movie_details', return_value={
        "details": {"id": 999999999, "title": "Large ID Movie"},
        "cast": [],
        "similar_movies": []
    }):
        response = client.get("/api/v1/media/movies/999999999")
        assert response.status_code == 200

    # Test with special characters in response data
    special_char_response = {
        "details": {
            "id": 123,
            "title": "Movie with 'Special' Chars & Symbols",
            "overview": "Overview with \"quotes\" and \n newlines"
        },
        "cast": [{"name": "Actor O'Brien", "character": "Dr. Smith-Jones"}],
        "similar_movies": []
    }

    with patch.object(TMDBService, 'get_movie_details', return_value=special_char_response):
        response = client.get("/api/v1/media/movies/123")
        assert response.status_code == 200
        data = response.json()
        assert "Special" in data["details"]["title"]
        assert "quotes" in data["details"]["overview"]

def test_media_endpoints_response_headers(mock_tmdb_service):
    """Test that media endpoints return proper response headers"""
    mock_response = {
        "details": {"id": 123, "title": "Header Test Movie"},
        "cast": [],
        "similar_movies": []
    }

    with patch.object(TMDBService, 'get_movie_details', return_value=mock_response):
        response = client.get("/api/v1/media/movies/123")

        assert response.status_code == 200
        assert "content-type" in response.headers
        assert "application/json" in response.headers["content-type"]

        # Check that response is JSON
        data = response.json()
        assert isinstance(data, dict)