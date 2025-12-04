import requests
import json
import asyncio
import sys
import os

# Add the project to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Fix the import path
from app.main import app
from fastapi.testclient import TestClient

# Create test client
client = TestClient(app)

def test_login_with_form_data():
    """Test login endpoint with form data"""
    print("Testing login with form data...")

    # Test data
    form_data = {
        "username": "testuser",
        "password": "testpassword123"
    }

    # Make request with form data
    response = client.post(
        "/api/v1/auth/login",
        data=form_data
    )

    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")

    if response.status_code == 200:
        print("✅ Form data login test PASSED")
        return True
    else:
        print("❌ Form data login test FAILED")
        return False

def test_login_with_json_data():
    """Test login endpoint with JSON data"""
    print("\nTesting login with JSON data...")

    # Test data
    json_data = {
        "username": "testuser",
        "password": "testpassword123"
    }

    # Make request with JSON data
    response = client.post(
        "/api/v1/auth/login",
        json=json_data
    )

    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")

    if response.status_code == 200:
        print("✅ JSON data login test PASSED")
        return True
    else:
        print("❌ JSON data login test FAILED")
        return False

def test_validation_error_handling():
    """Test that validation errors are properly handled"""
    print("\nTesting validation error handling...")

    # Send invalid data that should trigger validation error
    response = client.post(
        "/api/v1/auth/login",
        data={"invalid": "data"}
    )

    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")

    if response.status_code == 422:
        print("✅ Validation error handling test PASSED")
        return True
    else:
        print("❌ Validation error handling test FAILED")
        return False

if __name__ == "__main__":
    print("Running login endpoint tests...\n")

    # Run tests
    test1_passed = test_login_with_form_data()
    test2_passed = test_login_with_json_data()
    test3_passed = test_validation_error_handling()

    print(f"\nTest Results:")
    print(f"Form Data Test: {'PASSED' if test1_passed else 'FAILED'}")
    print(f"JSON Data Test: {'PASSED' if test2_passed else 'FAILED'}")
    print(f"Validation Error Test: {'PASSED' if test3_passed else 'FAILED'}")

    if all([test1_passed, test2_passed, test3_passed]):
        print("\n🎉 All tests PASSED! The fix is working correctly.")
    else:
        print("\n⚠️  Some tests failed. Please check the implementation.")