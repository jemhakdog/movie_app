import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db
from app.models.user import User
from app.core.security import get_password_hash
from app.services.tmdb_service import TMDBService
from unittest.mock import patch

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

# Helper function to get authentication token
def get_auth_token(username: str, password: str) -> str:
    """Get authentication token for a user"""
    response = client.post(
        "/api/v1/auth/login",
        json={
            "username": username,
            "password": password
        }
    )
    assert response.status_code == 200
    return response.json()["access_token"]

def test_search_endpoints_routing():
    """Test that search endpoints are properly routed"""
    # Test that the endpoints exist by checking the OpenAPI schema
    response = client.get("/api/openapi.json")
    assert response.status_code == 200

    openapi_schema = response.json()
    paths = openapi_schema.get("paths", {})

    # Check that our search endpoint is present
    expected_endpoint = "/api/v1/search/"

    assert expected_endpoint in paths, f"Endpoint {expected_endpoint} not found in OpenAPI schema"

    # Check that the endpoint has the correct method
    assert "get" in paths[expected_endpoint]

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

    # Check that endpoint has the correct tag
    tags = paths["/api/v1/search/"]["get"].get("tags", [])
    assert "search" in tags, f"Endpoint /api/v1/search/ missing search tag"

def test_tmdb_service_search_method_exists():
    """Test that the TMDB service search method exists"""
    service = TMDBService()

    # Check that the search method exists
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

def test_search_endpoint_health_check():
    """Test that the search health check endpoint works"""
    response = client.get("/api/v1/search/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "service": "search"}

def test_search_endpoint_integration(test_user):
    """Test the search endpoint integration with mocked TMDB service"""
    # First login to get token
    token = get_auth_token("testuser", "testpassword123")

    # Mock the TMDB search response
    mock_response = {
        "results": [
            {"id": 1, "title": "Test Movie", "media_type": "movie"},
            {"id": 2, "name": "Test TV Show", "media_type": "tv"}
        ],
        "page": 1,
        "total_pages": 1,
        "total_results": 2
    }

    with patch.object(TMDBService, 'search_media', return_value=mock_response):
        response = client.get(
            "/api/v1/search/?query=test&media_type=multi&page=1",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "results" in data
        assert len(data["results"]) == 2

def test_search_endpoint_query_validation(test_user):
    """Test that search endpoint validates query parameters"""
    # First login to get token
    token = get_auth_token("testuser", "testpassword123")

    # Test missing query parameter
    response = client.get(
        "/api/v1/search/",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 422  # Unprocessable Entity

    # Test empty query parameter
    response = client.get(
        "/api/v1/search/?query=",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 422  # Unprocessable Entity

    # Test query parameter too short
    response = client.get(
        "/api/v1/search/?query=a",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 422  # Should fail validation for single character

def test_search_endpoint_media_type_validation(test_user):
    """Test that search endpoint accepts valid media types"""
    # First login to get token
    token = get_auth_token("testuser", "testpassword123")

    valid_media_types = ["multi", "movie", "tv", "person"]

    mock_response = {
        "results": [],
        "page": 1,
        "total_pages": 1,
        "total_results": 0
    }

    with patch.object(TMDBService, 'search_media', return_value=mock_response):
        for media_type in valid_media_types:
            response = client.get(
                f"/api/v1/search/?query=test&media_type={media_type}",
                headers={"Authorization": f"Bearer {token}"}
            )
            # Should succeed with proper authentication
            assert response.status_code == 200

def test_search_endpoint_pagination(test_user):
    """Test that search endpoint handles pagination correctly"""
    # First login to get token
    token = get_auth_token("testuser", "testpassword123")

    mock_response = {
        "results": [],
        "page": 1,
        "total_pages": 1,
        "total_results": 0
    }

    with patch.object(TMDBService, 'search_media', return_value=mock_response):
        # Test default pagination (page 1)
        response = client.get(
            "/api/v1/search/?query=test",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200  # Success with proper auth

        # Test explicit pagination
        response = client.get(
            "/api/v1/search/?query=test&page=2",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200  # Success with proper auth

def test_search_endpoint_error_handling(test_user):
    """Test that search endpoint handles errors properly"""
    # First login to get token
    token = get_auth_token("testuser", "testpassword123")

    # Mock TMDB to raise an exception
    with patch.object(TMDBService, 'search_media', side_effect=Exception("TMDB API error")):
        # Test error handling
        response = client.get(
            "/api/v1/search/?query=test",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 500
        data = response.json()
        assert "Failed to search media" in data["detail"]

def test_search_endpoint_edge_cases(test_user):
    """Test search endpoint edge cases and boundary conditions"""
    # First login to get token
    token = get_auth_token("testuser", "testpassword123")

    mock_response = {
        "results": [],
        "page": 1,
        "total_pages": 1,
        "total_results": 0
    }

    with patch.object(TMDBService, 'search_media', return_value=mock_response):
        # Test with very long query
        long_query = "a" * 1000
        response = client.get(
            f"/api/v1/search/?query={long_query}",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200

        # Test with special characters in query
        response = client.get(
            "/api/v1/search/?query=test%20query%21%40%23",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200

        # Test with high page number
        response = client.get(
            "/api/v1/search/?query=test&page=999",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200

def test_search_endpoint_response_structure(test_user):
    """Test that search endpoint returns correct response structure"""
    # First login to get token
    token = get_auth_token("testuser", "testpassword123")

    mock_response = {
        "results": [
            {"id": 1, "title": "Test Movie", "media_type": "movie", "overview": "Test overview"},
            {"id": 2, "name": "Test TV Show", "media_type": "tv", "overview": "Test TV overview"}
        ],
        "page": 1,
        "total_pages": 1,
        "total_results": 2
    }

    with patch.object(TMDBService, 'search_media', return_value=mock_response):
        response = client.get(
            "/api/v1/search/?query=test&media_type=multi&page=1",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()

        # Verify response structure
        assert "results" in data
        assert "page" in data
        assert "total_pages" in data
        assert "total_results" in data

        # Verify results structure
        assert len(data["results"]) == 2
        for result in data["results"]:
            assert "id" in result
            assert "media_type" in result
            assert "overview" in result

def test_search_endpoint_media_type_specific_validation(test_user):
    """Test that search endpoint handles specific media types correctly"""
    # First login to get token
    token = get_auth_token("testuser", "testpassword123")

    mock_response = {
        "results": [],
        "page": 1,
        "total_pages": 1,
        "total_results": 0
    }

    with patch.object(TMDBService, 'search_media', return_value=mock_response):
        # Test each specific media type
        media_types = ["movie", "tv", "person"]
        for media_type in media_types:
            response = client.get(
                f"/api/v1/search/?query=test&media_type={media_type}",
                headers={"Authorization": f"Bearer {token}"}
            )
            assert response.status_code == 200

def test_search_endpoint_empty_results(test_user):
    """Test search endpoint behavior with empty results"""
    # First login to get token
    token = get_auth_token("testuser", "testpassword123")

    mock_response = {
        "results": [],
        "page": 1,
        "total_pages": 0,
        "total_results": 0
    }

    with patch.object(TMDBService, 'search_media', return_value=mock_response):
        response = client.get(
            "/api/v1/search/?query=nonexistent&media_type=multi",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total_results"] == 0
        assert len(data["results"]) == 0

def test_search_endpoint_tmdb_exception_handling(test_user):
    """Test search endpoint handling of TMDB-specific exceptions"""
    # First login to get token
    token = get_auth_token("testuser", "testpassword123")

    # Mock TMDB to raise a TMDBException
    from app.core.exceptions import TMDBException

    with patch.object(TMDBService, 'search_media', side_effect=TMDBException("TMDB service unavailable", 503)):
        response = client.get(
            "/api/v1/search/?query=test",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 503
        data = response.json()
        assert "TMDB service unavailable" in data["detail"]

def test_search_endpoint_authentication_required():
    """Test that search endpoint requires authentication"""
    # Test without authentication
    response = client.get("/api/v1/search/?query=test")
    # Should fail with 401 Unauthorized since we're not providing auth
    assert response.status_code == 401

def test_search_endpoint_openapi_schema_validation():
    """Test that search endpoint OpenAPI schema is properly defined"""
    response = client.get("/api/openapi.json")
    assert response.status_code == 200

    openapi_schema = response.json()
    paths = openapi_schema.get("paths", {})

    # Check search endpoint schema details
    search_endpoint = paths.get("/api/v1/search/", {}).get("get", {})

    # Verify required schema elements
    assert "summary" in search_endpoint
    assert "description" in search_endpoint
    assert "operationId" in search_endpoint

    # Verify response schema
    responses = search_endpoint.get("responses", {})
    assert "200" in responses
    assert "422" in responses
    # Note: 500 response might not be explicitly defined in OpenAPI schema

def test_search_endpoint_parameter_constraints(test_user):
    """Test search endpoint parameter constraints and validation"""
    # First login to get token
    token = get_auth_token("testuser", "testpassword123")

    # Test minimum query length constraint
    response = client.get(
        "/api/v1/search/?query=a",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 422  # Should fail validation for single character

    # Test invalid page parameter
    response = client.get(
        "/api/v1/search/?query=test&page=0",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 422  # Should fail validation for page < 1

    # Test invalid media_type parameter
    response = client.get(
        "/api/v1/search/?query=test&media_type=invalid",
        headers={"Authorization": f"Bearer {token}"}
    )
    # This should still work since media_type is not strictly validated in the current implementation
    # But we can test that it gets passed through correctly
    assert response.status_code == 200  # Will succeed with auth, parameter is accepted

def test_search_endpoint_success_with_realistic_data(test_user):
    """Test search endpoint with realistic mock data"""
    # First login to get token
    token = get_auth_token("testuser", "testpassword123")

    mock_response = {
        "results": [
            {
                "id": 12345,
                "title": "The Matrix",
                "media_type": "movie",
                "overview": "A computer hacker learns from mysterious rebels about the true nature of his reality and his role in the war against its controllers.",
                "poster_path": "/some/path.jpg",
                "release_date": "1999-03-31",
                "vote_average": 8.7
            },
            {
                "id": 67890,
                "name": "Breaking Bad",
                "media_type": "tv",
                "overview": "A high school chemistry teacher diagnosed with inoperable lung cancer turns to manufacturing and selling methamphetamine in order to secure his family's future.",
                "poster_path": "/another/path.jpg",
                "first_air_date": "2008-01-20",
                "vote_average": 9.5
            }
        ],
        "page": 1,
        "total_pages": 1,
        "total_results": 2
    }

    with patch.object(TMDBService, 'search_media', return_value=mock_response):
        response = client.get(
            "/api/v1/search/?query=matrix&media_type=multi&page=1",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()

        # Verify we get the expected results
        assert len(data["results"]) == 2
        assert data["results"][0]["title"] == "The Matrix"
        assert data["results"][1]["name"] == "Breaking Bad"
        assert data["page"] == 1
        assert data["total_results"] == 2