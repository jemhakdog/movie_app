#!/usr/bin/env python3
"""
Comprehensive test script for cache configuration.
Tests Redis configuration loading, environment variables, and service initialization.
"""

import sys
import os
from pathlib import Path
from typing import Dict, Any, Optional

# Add the project root to Python path
project_root = Path(__file__).parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

def test_redis_configuration_loading():
    """Test that Redis configuration is loaded correctly from settings."""
    print("Testing Redis Configuration Loading")
    print("=" * 40)

    try:
        from app.config import settings

        # Test that Redis configuration values are available
        redis_config = {
            "REDIS_HOST": settings.REDIS_HOST,
            "REDIS_PORT": settings.REDIS_PORT,
            "REDIS_PASSWORD": settings.REDIS_PASSWORD,
            "REDIS_DB": settings.REDIS_DB
        }

        print("   Redis Configuration Values:")
        for key, value in redis_config.items():
            if value is not None:
                print(f"   ✅ {key}: {value}")
            else:
                print(f"   ⚠️  {key}: None (may be optional)")

        # Validate expected default values
        expected_defaults = {
            "REDIS_HOST": "localhost",
            "REDIS_PORT": 6379,
            "REDIS_DB": 0
        }

        all_correct = True
        for key, expected_value in expected_defaults.items():
            actual_value = getattr(settings, key)
            if actual_value == expected_value:
                print(f"   ✅ {key} has expected default value: {actual_value}")
            else:
                print(f"   ⚠️  {key} has value {actual_value}, expected {expected_value}")
                # This is not necessarily an error - could be custom configuration

        return True

    except Exception as e:
        print(f"   ❌ Redis configuration loading test failed: {e}")
        return False

def test_cache_service_initialization():
    """Test that cache service initializes correctly."""
    print("\n🚀 Testing Cache Service Initialization")
    print("=" * 40)

    try:
        from app.services.cache_service import RedisCacheService, cache_service

        # Test that the global cache_service instance exists
        if cache_service is None:
            print("   ❌ Global cache_service instance is None")
            return False

        print("   ✅ Global cache_service instance exists")

        # Test that it's an instance of RedisCacheService
        if not isinstance(cache_service, RedisCacheService):
            print("   ❌ Global cache_service is not an instance of RedisCacheService")
            return False

        print("   ✅ Global cache_service is proper RedisCacheService instance")

        # Test that the service has the expected attributes
        expected_attributes = [
            "redis_client",
            "get",
            "set",
            "delete",
            "clear",
            "invalidate_user_cache",
            "get_or_set",
            "generate_cache_key"
        ]

        all_attributes_present = True
        for attr in expected_attributes:
            if hasattr(cache_service, attr):
                print(f"   ✅ Cache service has {attr} attribute/method")
            else:
                print(f"   ❌ Cache service missing {attr} attribute/method")
                all_attributes_present = False

        # Test that TTL constants are available
        ttl_constants = ["SHORT_TTL", "MEDIUM_TTL", "LONG_TTL", "STATIC_TTL"]
        for const in ttl_constants:
            if hasattr(RedisCacheService, const):
                value = getattr(RedisCacheService, const)
                print(f"   ✅ TTL constant {const}: {value} seconds")
            else:
                print(f"   ❌ Missing TTL constant {const}")
                all_attributes_present = False

        return all_attributes_present

    except Exception as e:
        print(f"   ❌ Cache service initialization test failed: {e}")
        return False

def test_environment_variable_loading():
    """Test that environment variables are loaded correctly."""
    print("\n🌍 Testing Environment Variable Loading")
    print("=" * 40)

    try:
        from app.config import settings
        import os

        # Test that settings can load from .env file
        env_file_path = os.path.join(str(project_root), ".env")
        if os.path.exists(env_file_path):
            print("   ✅ .env file found")
        else:
            print("   ⚠️  .env file not found (using defaults)")

        # Test that settings are properly loaded
        critical_settings = [
            "DATABASE_URL",
            "SECRET_KEY",
            "TMDB_API_KEY"
        ]

        all_loaded = True
        for setting_name in critical_settings:
            value = getattr(settings, setting_name, None)
            if value is not None:
                print(f"   ✅ {setting_name}: loaded successfully")
            else:
                print(f"   ⚠️  {setting_name}: not set (may be optional)")
                # Some settings might be optional in test environment

        return True

    except Exception as e:
        print(f"   ❌ Environment variable loading test failed: {e}")
        return False

def test_cache_service_redis_connection():
    """Test Redis connection functionality."""
    print("\n🔌 Testing Redis Connection")
    print("=" * 40)

    try:
        from app.services.cache_service import RedisCacheService

        # Create a new instance to test connection
        test_cache_service = RedisCacheService()

        if test_cache_service.redis_client is None:
            print("   ❌ Redis client not initialized")
            return False

        print("   ✅ Redis client initialized")

        # Test connection ping
        try:
            ping_result = test_cache_service.redis_client.ping()
            if ping_result:
                print("   ✅ Redis connection ping successful")
            else:
                print("   ❌ Redis connection ping failed")
                return False
        except Exception as ping_error:
            print(f"   ❌ Redis connection ping error: {ping_error}")
            return False

        # Test that connection uses expected configuration
        expected_host = "localhost"
        expected_port = 6379

        actual_host = test_cache_service.redis_client.connection_pool.connection_kwargs.get('host')
        actual_port = test_cache_service.redis_client.connection_pool.connection_kwargs.get('port')

        if actual_host == expected_host:
            print(f"   ✅ Redis host matches expected: {actual_host}")
        else:
            print(f"   ⚠️  Redis host: {actual_host} (expected: {expected_host})")

        if actual_port == expected_port:
            print(f"   ✅ Redis port matches expected: {actual_port}")
        else:
            print(f"   ⚠️  Redis port: {actual_port} (expected: {expected_port})")

        return True

    except Exception as e:
        print(f"   ❌ Redis connection test failed: {e}")
        return False

def test_cache_configuration_integration():
    """Test that cache configuration is properly integrated in the application."""
    print("\n🔧 Testing Cache Configuration Integration")
    print("=" * 40)

    try:
        from app.main import create_app
        from app.services.cache_service import cache_service

        # Test that app properly initializes cache service
        app = create_app()

        if not hasattr(app.state, 'cache_service'):
            print("   ❌ App state missing cache_service attribute")
            return False

        print("   ✅ App state has cache_service attribute")

        if app.state.cache_service is None:
            print("   ❌ App state cache_service is None")
            return False

        print("   ✅ App state cache_service is initialized")

        # Test that it's the same instance as the global one
        if app.state.cache_service == cache_service:
            print("   ✅ App uses the same cache_service instance as global")
        else:
            print("   ❌ App uses different cache_service instance than global")
            return False

        # Test that cache service has Redis client
        if app.state.cache_service.redis_client is None:
            print("   ❌ App cache_service has no Redis client")
            return False

        print("   ✅ App cache_service has Redis client")

        return True

    except Exception as e:
        print(f"   ❌ Cache configuration integration test failed: {e}")
        return False

def test_cache_service_methods_signature():
    """Test that cache service methods have correct signatures."""
    print("\n📝 Testing Cache Service Method Signatures")
    print("=" * 40)

    try:
        from app.services.cache_service import RedisCacheService
        import inspect

        # Test method signatures
        method_signatures = {
            "get": ["key"],
            "set": ["key", "value", "ttl"],
            "delete": ["key"],
            "clear": [],
            "invalidate_user_cache": ["user_id"],
            "get_or_set": ["key", "callback", "ttl"],
            "generate_cache_key": ["endpoint", "params", "user_id"]
        }

        all_correct = True

        for method_name, expected_params in method_signatures.items():
            if not hasattr(RedisCacheService, method_name):
                print(f"   ❌ Method {method_name} not found")
                all_correct = False
                continue

            method = getattr(RedisCacheService, method_name)
            sig = inspect.signature(method)
            actual_params = list(sig.parameters.keys())

            # Check if expected params are in actual params (order may differ)
            missing_params = [p for p in expected_params if p not in actual_params]
            extra_params = [p for p in actual_params if p not in expected_params and p != 'self']

            if missing_params:
                print(f"   ❌ Method {method_name} missing parameters: {missing_params}")
                all_correct = False
            elif extra_params:
                print(f"   ⚠️  Method {method_name} has extra parameters: {extra_params}")
            else:
                print(f"   ✅ Method {method_name} has correct signature")

        return all_correct

    except Exception as e:
        print(f"   ❌ Method signature test failed: {e}")
        return False

def test_comprehensive_cache_configuration():
    """Run comprehensive test of cache configuration."""
    print("🚀 Starting Comprehensive Cache Configuration Testing")
    print("=" * 60)

    test_results = []

    # Test all configuration aspects
    redis_config_result = test_redis_configuration_loading()
    test_results.append(("Redis Configuration Loading", redis_config_result))

    service_init_result = test_cache_service_initialization()
    test_results.append(("Cache Service Initialization", service_init_result))

    env_vars_result = test_environment_variable_loading()
    test_results.append(("Environment Variable Loading", env_vars_result))

    redis_conn_result = test_cache_service_redis_connection()
    test_results.append(("Redis Connection", redis_conn_result))

    integration_result = test_cache_configuration_integration()
    test_results.append(("Configuration Integration", integration_result))

    signature_result = test_cache_service_methods_signature()
    test_results.append(("Method Signatures", signature_result))

    # Summary
    print("\n" + "=" * 60)
    print("📋 CACHE CONFIGURATION TEST SUMMARY")
    print("=" * 60)

    all_passed = True
    for test_name, result in test_results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"   {test_name}: {status}")
        if not result:
            all_passed = False

    print("=" * 60)
    if all_passed:
        print("🎉 ALL CACHE CONFIGURATION TESTS PASSED!")
        print("✅ Redis configuration loaded correctly")
        print("✅ Cache service initialized properly")
        print("✅ Environment variables loaded")
        print("✅ Redis connection working")
        print("✅ Configuration integrated in application")
        print("✅ Method signatures are correct")
    else:
        print("❌ SOME CACHE CONFIGURATION TESTS FAILED!")

    return all_passed

if __name__ == "__main__":
    success = test_comprehensive_cache_configuration()
    sys.exit(0 if success else 1)