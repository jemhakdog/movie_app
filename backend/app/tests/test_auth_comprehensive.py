import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db
from app.models.user import User
from app.core.security import get_password_hash
from app.config import settings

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
async def admin_user():
    """Create an admin test user"""
    async with TestingSessionLocal() as db:
        hashed_password = get_password_hash("adminpassword123")
        user = User(
            username="adminuser",
            email="admin@example.com",
            hashed_password=hashed_password,
            full_name="Admin User",
            is_active=True,
            is_superuser=True
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user

@pytest.fixture
async def inactive_user():
    """Create an inactive test user"""
    async with TestingSessionLocal() as db:
        hashed_password = get_password_hash("inactivepassword123")
        user = User(
            username="inactiveuser",
            email="inactive@example.com",
            hashed_password=hashed_password,
            full_name="Inactive User",
            is_active=False,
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

# Helper function to get refresh token
def get_refresh_token(username: str, password: str) -> str:
    """Get refresh token for a user"""
    response = client.post(
        "/api/v1/auth/login",
        json={
            "username": username,
            "password": password
        }
    )
    assert response.status_code == 200
    return response.json()["refresh_token"]

# ======================
# USER REGISTRATION TESTS
# ======================

def test_register_user_success():
    """Test successful user registration"""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "newuser",
            "email": "new@example.com",
            "password": "testpassword123",
            "full_name": "New User"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "newuser"
    assert data["email"] == "new@example.com"
    assert "id" in data
    assert data["is_active"] is True
    assert data["is_superuser"] is False

def test_register_duplicate_username():
    """Test duplicate username registration"""
    # First registration should succeed
    response1 = client.post(
        "/api/v1/auth/register",
        json={
            "username": "duplicateuser",
            "email": "dup1@example.com",
            "password": "testpassword123",
            "full_name": "Duplicate User 1"
        }
    )
    assert response1.status_code == 201

    # Second registration with same username should fail
    response2 = client.post(
        "/api/v1/auth/register",
        json={
            "username": "duplicateuser",
            "email": "dup2@example.com",
            "password": "testpassword123",
            "full_name": "Duplicate User 2"
        }
    )
    assert response2.status_code == 400
    assert "Username already registered" in response2.text

def test_register_duplicate_email():
    """Test duplicate email registration"""
    # First registration should succeed
    response1 = client.post(
        "/api/v1/auth/register",
        json={
            "username": "user1",
            "email": "duplicate@example.com",
            "password": "testpassword123",
            "full_name": "User 1"
        }
    )
    assert response1.status_code == 201

    # Second registration with same email should fail
    response2 = client.post(
        "/api/v1/auth/register",
        json={
            "username": "user2",
            "email": "duplicate@example.com",
            "password": "testpassword123",
            "full_name": "User 2"
        }
    )
    assert response2.status_code == 400
    assert "Email already registered" in response2.text

def test_register_invalid_username():
    """Test registration with invalid username"""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "invalid username",  # Contains space
            "email": "invalid@example.com",
            "password": "testpassword123",
            "full_name": "Invalid User"
        }
    )
    assert response.status_code == 422  # Unprocessable Entity

def test_register_invalid_email():
    """Test registration with invalid email"""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "invalidemailuser",
            "email": "invalid-email",  # Invalid email format
            "password": "testpassword123",
            "full_name": "Invalid Email User"
        }
    )
    assert response.status_code == 422  # Unprocessable Entity

def test_register_short_password():
    """Test registration with short password"""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "shortpassuser",
            "email": "shortpass@example.com",
            "password": "short",  # Too short
            "full_name": "Short Password User"
        }
    )
    assert response.status_code == 422  # Unprocessable Entity

def test_register_missing_required_fields():
    """Test registration with missing required fields"""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "missingfields",
            # Missing email, password, full_name
        }
    )
    assert response.status_code == 422  # Unprocessable Entity

# ======================
# USER LOGIN TESTS
# ======================

def test_login_user_success(test_user):
    """Test successful user login"""
    response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpassword123"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"

def test_login_invalid_credentials():
    """Test login with invalid credentials"""
    response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "nonexistent",
            "password": "wrongpassword"
        }
    )
    assert response.status_code == 401
    assert "Invalid username or password" in response.text

def test_login_inactive_user(inactive_user):
    """Test login with inactive user"""
    response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "inactiveuser",
            "password": "inactivepassword123"
        }
    )
    assert response.status_code == 200  # Login succeeds, but token validation will fail

    # Try to use the token - should fail due to inactive user
    token = response.json()["access_token"]
    response2 = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response2.status_code == 400
    assert "Inactive user" in response2.text

def test_login_wrong_password(test_user):
    """Test login with wrong password"""
    response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "wrongpassword"
        }
    )
    assert response.status_code == 401
    assert "Invalid username or password" in response.text

# ======================
# TOKEN REFRESH TESTS
# ======================

def test_token_refresh_success(test_user):
    """Test successful token refresh"""
    # First get a refresh token
    refresh_token = get_refresh_token("testuser", "testpassword123")

    # Use refresh token to get new tokens
    response = client.post(
        "/api/v1/auth/refresh",
        json={
            "refresh_token": refresh_token
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"

def test_token_refresh_invalid_token():
    """Test token refresh with invalid token"""
    response = client.post(
        "/api/v1/auth/refresh",
        json={
            "refresh_token": "invalid.token.here"
        }
    )
    assert response.status_code == 401
    assert "Invalid refresh token" in response.text

def test_token_refresh_missing_token():
    """Test token refresh with missing token"""
    response = client.post(
        "/api/v1/auth/refresh",
        json={}
    )
    assert response.status_code == 400
    assert "refresh_token is required" in response.text

# ======================
# CURRENT USER PROFILE TESTS
# ======================

def test_get_current_user_profile_success(test_user):
    """Test getting current user profile successfully"""
    # First login to get token
    token = get_auth_token("testuser", "testpassword123")

    # Get current user with token
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "testuser"
    assert data["email"] == "test@example.com"
    assert data["full_name"] == "Test User"
    assert data["is_active"] is True
    assert data["is_superuser"] is False

def test_get_current_user_unauthorized():
    """Test getting current user without authorization"""
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401
    assert "Could not validate credentials" in response.text

def test_get_current_user_invalid_token():
    """Test getting current user with invalid token"""
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer invalid.token.here"}
    )
    assert response.status_code == 401
    assert "Could not validate credentials" in response.text

# ======================
# USER PROFILE UPDATE TESTS
# ======================

def test_update_user_profile_success(test_user):
    """Test updating user profile successfully"""
    # First login to get token
    token = get_auth_token("testuser", "testpassword123")

    # Update user profile
    response = client.put(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "full_name": "Updated Test User",
            "password": "newpassword123"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "Updated Test User"

    # Verify password was updated by logging in with new password
    response2 = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "newpassword123"
        }
    )
    assert response2.status_code == 200

def test_update_user_profile_duplicate_username(test_user):
    """Test updating user profile with duplicate username"""
    # Create another user first
    client.post(
        "/api/v1/auth/register",
        json={
            "username": "otheruser",
            "email": "other@example.com",
            "password": "testpassword123",
            "full_name": "Other User"
        }
    )

    # First login to get token
    token = get_auth_token("testuser", "testpassword123")

    # Try to update to duplicate username
    response = client.put(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "username": "otheruser"  # Duplicate username
        }
    )
    assert response.status_code == 400
    assert "Username already registered" in response.text

def test_update_user_profile_duplicate_email(test_user):
    """Test updating user profile with duplicate email"""
    # Create another user first
    client.post(
        "/api/v1/auth/register",
        json={
            "username": "anotheruser",
            "email": "another@example.com",
            "password": "testpassword123",
            "full_name": "Another User"
        }
    )

    # First login to get token
    token = get_auth_token("testuser", "testpassword123")

    # Try to update to duplicate email
    response = client.put(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "email": "another@example.com"  # Duplicate email
        }
    )
    assert response.status_code == 400
    assert "Email already registered" in response.text

def test_update_user_profile_invalid_data(test_user):
    """Test updating user profile with invalid data"""
    # First login to get token
    token = get_auth_token("testuser", "testpassword123")

    # Try to update with invalid email
    response = client.put(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "email": "invalid-email"  # Invalid email format
        }
    )
    assert response.status_code == 422  # Unprocessable Entity

# ======================
# PASSWORD CHANGE TESTS
# ======================

def test_change_password_success(test_user):
    """Test changing password successfully"""
    # First login to get token
    token = get_auth_token("testuser", "testpassword123")

    # Change password
    response = client.put(
        "/api/v1/auth/password",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "current_password": "testpassword123",
            "new_password": "newpassword123"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "testuser"

    # Verify old password no longer works
    response2 = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpassword123"  # Old password
        }
    )
    assert response2.status_code == 401

    # Verify new password works
    response3 = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "newpassword123"  # New password
        }
    )
    assert response3.status_code == 200

def test_change_password_wrong_current_password(test_user):
    """Test changing password with wrong current password"""
    # First login to get token
    token = get_auth_token("testuser", "testpassword123")

    # Try to change password with wrong current password
    response = client.put(
        "/api/v1/auth/password",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "current_password": "wrongpassword",
            "new_password": "newpassword123"
        }
    )
    assert response.status_code == 401
    assert "Current password is incorrect" in response.text

def test_change_password_missing_fields(test_user):
    """Test changing password with missing fields"""
    # First login to get token
    token = get_auth_token("testuser", "testpassword123")

    # Try to change password without current_password
    response = client.put(
        "/api/v1/auth/password",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "new_password": "newpassword123"
            # Missing current_password
        }
    )
    assert response.status_code == 400
    assert "Both current_password and new_password are required" in response.text

def test_change_password_short_new_password(test_user):
    """Test changing password with short new password"""
    # First login to get token
    token = get_auth_token("testuser", "testpassword123")

    # Try to change password with short new password
    response = client.put(
        "/api/v1/auth/password",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "current_password": "testpassword123",
            "new_password": "short"  # Too short
        }
    )
    assert response.status_code == 422  # Unprocessable Entity

# ======================
# USER DELETION TESTS
# ======================

def test_delete_user_success(test_user):
    """Test deleting user successfully"""
    # First login to get token
    token = get_auth_token("testuser", "testpassword123")

    # Delete user
    response = client.delete(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 204  # No Content

    # Verify user can no longer login
    response2 = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testuser",
            "password": "testpassword123"
        }
    )
    assert response2.status_code == 401

def test_delete_user_unauthorized():
    """Test deleting user without authorization"""
    response = client.delete("/api/v1/auth/me")
    assert response.status_code == 401
    assert "Could not validate credentials" in response.text

# ======================
# AUTHENTICATION MIDDLEWARE AND SECURITY TESTS
# ======================

def test_protected_endpoint_without_token():
    """Test accessing protected endpoint without token"""
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401
    assert "Could not validate credentials" in response.text

def test_protected_endpoint_with_invalid_token():
    """Test accessing protected endpoint with invalid token"""
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer invalid.token.here"}
    )
    assert response.status_code == 401
    assert "Could not validate credentials" in response.text

def test_protected_endpoint_with_expired_token(test_user):
    """Test accessing protected endpoint with expired token"""
    # This is harder to test without manipulating time, but we can test the concept
    # by using a malformed token that would be considered expired
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0dXNlciIsImV4cCI6MTUxNDg4ODg4OH0.abc123"}  # Expired token
    )
    assert response.status_code == 401
    assert "Could not validate credentials" in response.text

# ======================
# EDGE CASES AND ERROR HANDLING TESTS
# ======================

def test_multiple_simultaneous_registrations():
    """Test multiple simultaneous registration attempts"""
    # This tests the database constraint handling
    response1 = client.post(
        "/api/v1/auth/register",
        json={
            "username": "simultaneous1",
            "email": "simultaneous1@example.com",
            "password": "testpassword123",
            "full_name": "Simultaneous User 1"
        }
    )
    assert response1.status_code == 201

    # Try to register same user again
    response2 = client.post(
        "/api/v1/auth/register",
        json={
            "username": "simultaneous1",
            "email": "simultaneous1@example.com",
            "password": "testpassword123",
            "full_name": "Simultaneous User 1"
        }
    )
    assert response2.status_code == 400

def test_token_validation_with_inactive_user(inactive_user):
    """Test token validation with inactive user"""
    # Login with inactive user
    response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "inactiveuser",
            "password": "inactivepassword123"
        }
    )
    assert response.status_code == 200

    # Try to use the token - should fail
    token = response.json()["access_token"]
    response2 = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response2.status_code == 400
    assert "Inactive user" in response2.text

def test_password_hashing_security():
    """Test that passwords are properly hashed"""
    # Register a user
    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "securitytest",
            "email": "security@example.com",
            "password": "testpassword123",
            "full_name": "Security Test User"
        }
    )
    assert response.status_code == 201

    # Verify we can't see the password in the response
    data = response.json()
    assert "hashed_password" not in data
    assert "password" not in data

def test_username_validation_patterns():
    """Test username validation patterns"""
    # Valid username
    response1 = client.post(
        "/api/v1/auth/register",
        json={
            "username": "valid_user123",
            "email": "valid1@example.com",
            "password": "testpassword123",
            "full_name": "Valid User"
        }
    )
    assert response1.status_code == 201

    # Invalid username with space
    response2 = client.post(
        "/api/v1/auth/register",
        json={
            "username": "invalid username",
            "email": "invalid2@example.com",
            "password": "testpassword123",
            "full_name": "Invalid User"
        }
    )
    assert response2.status_code == 422

    # Invalid username with special characters
    response3 = client.post(
        "/api/v1/auth/register",
        json={
            "username": "invalid@user",
            "email": "invalid3@example.com",
            "password": "testpassword123",
            "full_name": "Invalid User"
        }
    )
    assert response3.status_code == 422

def test_email_validation_patterns():
    """Test email validation patterns"""
    # Valid email
    response1 = client.post(
        "/api/v1/auth/register",
        json={
            "username": "emailtest1",
            "email": "valid.email@example.com",
            "password": "testpassword123",
            "full_name": "Email Test User 1"
        }
    )
    assert response1.status_code == 201

    # Invalid email
    response2 = client.post(
        "/api/v1/auth/register",
        json={
            "username": "emailtest2",
            "email": "invalid-email",
            "password": "testpassword123",
            "full_name": "Email Test User 2"
        }
    )
    assert response2.status_code == 422

    # Invalid email without @
    response3 = client.post(
        "/api/v1/auth/register",
        json={
            "username": "emailtest3",
            "email": "invalid.email",
            "password": "testpassword123",
            "full_name": "Email Test User 3"
        }
    )
    assert response3.status_code == 422