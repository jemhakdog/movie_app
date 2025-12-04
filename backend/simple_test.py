import requests
import json
import subprocess
import time
import os
import signal
import sys

def start_server():
    """Start the FastAPI server in the background"""
    print("Starting FastAPI server...")
    try:
        # Start the server in background
        proc = subprocess.Popen(
            ["python", "app/main.py"],
            cwd="fastapi_project",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            shell=True
        )
        print(f"Server started with PID: {proc.pid}")

        # Wait a bit for server to start
        time.sleep(3)

        return proc
    except Exception as e:
        print(f"Failed to start server: {e}")
        return None

def test_login_endpoints():
    """Test the login endpoint with both form and JSON data"""
    base_url = "http://localhost:8000"

    print("Testing login endpoints...")

    # Test 1: Form data (the original issue)
    print("\n1. Testing form data login...")
    form_data = {
        "username": "jem",
        "password": "Jemcarlo.123"
    }

    try:
        response = requests.post(
            f"{base_url}/api/v1/auth/login",
            data=form_data
        )
        print(f"Form data response - Status: {response.status_code}")
        print(f"Response: {response.text}")

        if response.status_code == 200:
            print("✅ Form data test PASSED")
        else:
            print("❌ Form data test FAILED")
    except Exception as e:
        print(f"❌ Form data test ERROR: {e}")

    # Test 2: JSON data
    print("\n2. Testing JSON data login...")
    json_data = {
        "username": "jem",
        "password": "Jemcarlo.123"
    }

    try:
        response = requests.post(
            f"{base_url}/api/v1/auth/login",
            json=json_data,
            headers={"Content-Type": "application/json"}
        )
        print(f"JSON data response - Status: {response.status_code}")
        print(f"Response: {response.text}")

        if response.status_code == 200:
            print("✅ JSON data test PASSED")
        else:
            print("❌ JSON data test FAILED")
    except Exception as e:
        print(f"❌ JSON data test ERROR: {e}")

    # Test 3: Invalid data (should trigger validation error)
    print("\n3. Testing validation error handling...")
    invalid_data = {
        "invalid": "data"
    }

    try:
        response = requests.post(
            f"{base_url}/api/v1/auth/login",
            data=invalid_data
        )
        print(f"Validation error response - Status: {response.status_code}")
        print(f"Response: {response.text}")

        if response.status_code == 422:
            print("✅ Validation error test PASSED")
        else:
            print("❌ Validation error test FAILED")
    except Exception as e:
        print(f"❌ Validation error test ERROR: {e}")

def stop_server(proc):
    """Stop the server process"""
    if proc:
        print("\nStopping server...")
        try:
            if sys.platform == "win32":
                # Windows
                proc.send_signal(signal.CTRL_BREAK_EVENT)
            else:
                # Unix
                proc.terminate()
            proc.wait(timeout=5)
            print("Server stopped successfully")
        except Exception as e:
            print(f"Error stopping server: {e}")
            proc.kill()

if __name__ == "__main__":
    print("Starting login endpoint test...")

    # Start server
    server_proc = start_server()

    if server_proc:
        try:
            # Run tests
            test_login_endpoints()
        finally:
            # Stop server
            stop_server(server_proc)
    else:
        print("Could not start server for testing")

    print("\nTest completed.")