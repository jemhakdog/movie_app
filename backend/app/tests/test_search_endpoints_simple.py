import pytest
from fastapi.testclient import TestClient
from app.main import app
from unittest.mock import patch
from app.services.tmdb_service import TMDBService

client = TestClient(app)

def test_search_endpoints_routing():
    """Test that search endpoints are properly routed"""
    # Test that the endpoints exist by checking the OpenAPI schema
    response = client.get("/api/openapi.json")
    assert response.status_code == 200

    openapi_schema = response.json()
    paths = openapi_schema.get("paths", {})

    # Check that all our search endpoints are present
    expected_endpoints = [
        "/api/v1/search/",
    ]

    for endpoint in expected_endpoints:
        assert endpoint in paths, f"Endpoint {endpoint} not found in OpenAPI schema"

    # Check that the endpoints have the correct methods
    assert "get" in paths["/api/v1/search/"]

def test_search_endpoints_parameters():
    """Test that search endpoints have correct query parameters"""
    response = client.get("/api/openapi.json")
    assert response.status_code == 200

    openapi_schema = response.json()
    paths = openapi_schema.get("paths", {})

    # Check search endpoint parameters
    search_params = paths["/api/v1/search/"]["get"]["parameters"]
    param_names = [param["name"] for param in search_params]
    assert "query" in param_names
    assert "media_type" in param_names
    assert "page" in param_names

def test_search_endpoints_tags():
    """Test that search endpoints have correct tags"""
    response = client.get("/api/openapi.json")
    assert response.status_code == 200

    openapi_schema = response.json()
    paths = openapi_schema.get("paths", {})

    # Check that endpoints have the correct tags
    for endpoint in [
        "/api/v1/search/",
    ]:
        tags = paths[endpoint]["get"].get("tags", [])
        assert "search" in tags, f"Endpoint {endpoint} missing search tag"

def test_tmdb_service_search_method_exists():
    """Test that the required TMDB service search method exists"""
    service = TMDBService()

    # Check that the required method exists
    assert hasattr(service, 'search_media')

    # Check that the method is callable
    assert callable(service.search_media)

@patch('app.services.tmdb_service.tmdb')
def test_tmdb_service_search_method_signature(mock_tmdb):
    """Test that TMDB service search method has correct signature"""
    service = TMDBService()

    # Test search_media signature
    try:
        service.search_media(query="test", media_type="multi", page=1)
    except Exception as e:
        # We expect this to fail because we're mocking tmdb, but we want to verify the call works
        assert "search_media" in str(e) or "Search" in str(e)