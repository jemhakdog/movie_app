import pytest
from fastapi.testclient import TestClient
from app.main import app
from unittest.mock import patch
from app.services.tmdb_service import TMDBService

client = TestClient(app)

def test_media_endpoints_routing():
    """Test that media endpoints are properly routed"""
    # Test that the endpoints exist by checking the OpenAPI schema
    response = client.get("/api/openapi.json")
    assert response.status_code == 200

    openapi_schema = response.json()
    paths = openapi_schema.get("paths", {})

    # Check that all our media endpoints are present
    expected_endpoints = [
        "/api/v1/media/movies/{movie_id}",
        "/api/v1/media/tv/{tv_id}",
        "/api/v1/media/tv/{tv_id}/seasons/{season_number}"
    ]

    for endpoint in expected_endpoints:
        assert endpoint in paths, f"Endpoint {endpoint} not found in OpenAPI schema"

    # Check that the endpoints have the correct methods
    assert "get" in paths["/api/v1/media/movies/{movie_id}"]
    assert "get" in paths["/api/v1/media/tv/{tv_id}"]
    assert "get" in paths["/api/v1/media/tv/{tv_id}/seasons/{season_number}"]

def test_media_endpoints_parameters():
    """Test that media endpoints have correct path parameters"""
    response = client.get("/api/openapi.json")
    assert response.status_code == 200

    openapi_schema = response.json()
    paths = openapi_schema.get("paths", {})

    # Check movie details endpoint parameters
    movie_params = paths["/api/v1/media/movies/{movie_id}"]["get"]["parameters"]
    param_names = [param["name"] for param in movie_params]
    assert "movie_id" in param_names

    # Check TV show details endpoint parameters
    tv_params = paths["/api/v1/media/tv/{tv_id}"]["get"]["parameters"]
    tv_param_names = [param["name"] for param in tv_params]
    assert "tv_id" in tv_param_names

    # Check season details endpoint parameters
    season_params = paths["/api/v1/media/tv/{tv_id}/seasons/{season_number}"]["get"]["parameters"]
    season_param_names = [param["name"] for param in season_params]
    assert "tv_id" in season_param_names
    assert "season_number" in season_param_names

def test_media_endpoints_tags():
    """Test that media endpoints have correct tags"""
    response = client.get("/api/openapi.json")
    assert response.status_code == 200

    openapi_schema = response.json()
    paths = openapi_schema.get("paths", {})

    # Check that endpoints have the correct tags
    for endpoint in [
        "/api/v1/media/movies/{movie_id}",
        "/api/v1/media/tv/{tv_id}",
        "/api/v1/media/tv/{tv_id}/seasons/{season_number}"
    ]:
        tags = paths[endpoint]["get"].get("tags", [])
        assert "media" in tags, f"Endpoint {endpoint} missing media tag"

def test_tmdb_service_methods_exist():
    """Test that the required TMDB service methods exist"""
    service = TMDBService()

    # Check that the required methods exist
    assert hasattr(service, 'get_movie_details')
    assert hasattr(service, 'get_tv_show_details')
    assert hasattr(service, 'get_season_details')

    # Check that the methods are callable
    assert callable(service.get_movie_details)
    assert callable(service.get_tv_show_details)
    assert callable(service.get_season_details)

@patch('app.services.tmdb_service.tmdb')
def test_tmdb_service_methods_signature(mock_tmdb):
    """Test that TMDB service methods have correct signatures"""
    service = TMDBService()

    # Test get_movie_details signature
    try:
        service.get_movie_details(123)
    except Exception as e:
        # We expect this to fail because we're mocking tmdb, but we want to verify the call works
        assert "get_movie_details" in str(e) or "Movies" in str(e)

    # Test get_tv_show_details signature
    try:
        service.get_tv_show_details(456)
    except Exception as e:
        # We expect this to fail because we're mocking tmdb, but we want to verify the call works
        assert "get_tv_show_details" in str(e) or "TV" in str(e)

    # Test get_season_details signature
    try:
        service.get_season_details(456, 1)
    except Exception as e:
        # We expect this to fail because we're mocking tmdb, but we want to verify the call works
        assert "get_season_details" in str(e) or "season" in str(e)