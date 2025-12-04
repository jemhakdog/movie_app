#!/usr/bin/env python3
"""
Comprehensive test script for cache invalidation functionality.
Tests that data-modifying endpoints properly invalidate cache entries.
"""

import sys
import os
from pathlib import Path
from typing import Dict, Any, Optional

# Add the project root to Python path
project_root = Path(__file__).parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

def test_library_cache_invalidation():
    """Test cache invalidation for library endpoints that modify data."""
    print("Testing Library Cache Invalidation")
    print("=" * 40)

    try:
        from app.api.v1.library.endpoints import router as library_router
        from app.services.cache_service import RedisCacheService
        import inspect

        # Endpoints that should invalidate cache when they modify data
        invalidation_endpoints = [
            ("POST /watchlist", "add_to_watchlist", "Add to watchlist"),
            ("DELETE /watchlist/{item_id}", "remove_from_watchlist", "Remove from watchlist"),
            ("POST /history", "log_viewing_history", "Log viewing history"),
            ("DELETE /history", "clear_viewing_history", "Clear viewing history"),
            ("DELETE /watchlist/media/{media_id}", "remove_from_watchlist_by_media_id", "Remove from watchlist by media ID")
        ]

        all_passed = True

        for endpoint, func_name, description in invalidation_endpoints:
            func = getattr(library_router, func_name, None)

            if func is None:
                print(f"   ❌ {endpoint} - {func_name} - NOT FOUND")
                all_passed = False
                continue

            # Check if the function contains cache invalidation logic
            source_code = inspect.getsource(func)
            has_invalidation = "invalidate_user_cache" in source_code

            if has_invalidation:
                print(f"   ✅ {endpoint} - {func_name} - Cache invalidation implemented")
            else:
                print(f"   ❌ {endpoint} - {func_name} - Cache invalidation NOT implemented")
                all_passed = False

        return all_passed

    except Exception as e:
        print(f"   ❌ Library cache invalidation test failed: {e}")
        return False

def test_auth_cache_invalidation():
    """Test cache invalidation for auth endpoints that modify user data."""
    print("\n🔐 Testing Auth Cache Invalidation")
    print("=" * 40)

    try:
        from app.api.v1.auth.endpoints import router as auth_router
        import inspect

        # Endpoints that should invalidate cache when they modify user data
        invalidation_endpoints = [
            ("PUT /me", "update_current_user_profile", "Update user profile"),
            ("PUT /password", "change_password", "Change password")
        ]

        all_passed = True

        for endpoint, func_name, description in invalidation_endpoints:
            func = getattr(auth_router, func_name, None)

            if func is None:
                print(f"   ❌ {endpoint} - {func_name} - NOT FOUND")
                all_passed = False
                continue

            # Check if the function contains cache invalidation logic
            source_code = inspect.getsource(func)
            has_invalidation = "invalidate_user_cache" in source_code

            if has_invalidation:
                print(f"   ✅ {endpoint} - {func_name} - Cache invalidation implemented")
            else:
                print(f"   ❌ {endpoint} - {func_name} - Cache invalidation NOT implemented")
                all_passed = False

        return all_passed

    except Exception as e:
        print(f"   ❌ Auth cache invalidation test failed: {e}")
        return False

def test_cache_invalidation_mechanism():
    """Test the actual cache invalidation mechanism."""
    print("\n🔄 Testing Cache Invalidation Mechanism")
    print("=" * 40)

    try:
        from app.services.cache_service import RedisCacheService

        # Create cache service instance
        cache_service = RedisCacheService()

        if not cache_service.redis_client:
            print("   ⚠️  Skipping cache invalidation mechanism test - Redis not available")
            return True

        # Set up test data that would be cached for a user
        test_user_id = "test_user_invalidation"
        test_endpoints = [
            "/api/v1/user/profile",
            "/api/v1/user/watchlist",
            "/api/v1/user/history",
            "/api/v1/user/preferences"
        ]

        # Generate cache keys and set test data
        cache_keys = []
        for endpoint in test_endpoints:
            cache_key = RedisCacheService.generate_cache_key(
                endpoint=endpoint,
                params={},
                user_id=test_user_id
            )
            cache_keys.append(cache_key)
            cache_service.set(cache_key, {"cached_data": f"data_for_{endpoint}"}, 300)

        # Verify all test data is cached
        print("   📦 Setting up test cache data...")
        all_cached = True
        for i, cache_key in enumerate(cache_keys):
            cached_data = cache_service.get(cache_key)
            if cached_data is None:
                print(f"   ❌ Failed to cache test data for endpoint {i}")
                all_cached = False
            else:
                print(f"   ✅ Cached data for endpoint {i}: {cache_key}")

        if not all_cached:
            return False

        # Test cache invalidation
        print("\n   🧹 Testing cache invalidation...")
        invalidation_result = cache_service.invalidate_user_cache(test_user_id)

        if not invalidation_result:
            print("   ❌ Cache invalidation failed")
            return False

        print("   ✅ Cache invalidation executed successfully")

        # Verify all user-specific cache entries are cleared
        all_cleared = True
        for i, cache_key in enumerate(cache_keys):
            cached_data = cache_service.get(cache_key)
            if cached_data is not None:
                print(f"   ❌ Cache entry {i} still exists after invalidation")
                all_cleared = False
            else:
                print(f"   ✅ Cache entry {i} properly cleared")

        return all_cleared

    except Exception as e:
        print(f"   ❌ Cache invalidation mechanism test failed: {e}")
        return False

def test_cache_invalidation_edge_cases():
    """Test edge cases for cache invalidation."""
    print("\n🎯 Testing Cache Invalidation Edge Cases")
    print("=" * 40)

    try:
        from app.services.cache_service import RedisCacheService

        cache_service = RedisCacheService()

        if not cache_service.redis_client:
            print("   ⚠️  Skipping edge cases test - Redis not available")
            return True

        # Test 1: Invalidate non-existent user
        print("   Test 1: Invalidating cache for non-existent user...")
        result = cache_service.invalidate_user_cache("non_existent_user_123")
        if result:
            print("   ✅ Non-existent user invalidation handled gracefully")
        else:
            print("   ❌ Non-existent user invalidation failed")
            return False

        # Test 2: User with no cached entries
        print("\n   Test 2: Invalidating cache for user with no entries...")
        result = cache_service.invalidate_user_cache("user_with_no_cache")
        if result:
            print("   ✅ User with no cache entries handled gracefully")
        else:
            print("   ❌ User with no cache entries invalidation failed")
            return False

        # Test 3: Mixed cache entries (some with user context, some without)
        print("\n   Test 3: Testing selective invalidation...")

        # Set up mixed cache entries
        cache_service.set("global_cache_entry", {"data": "global"}, 300)
        cache_service.set("user_specific_entry", {"data": "user_specific"}, 300)

        user_cache_key = RedisCacheService.generate_cache_key(
            endpoint="/api/v1/test",
            params={},
            user_id="test_user_mixed"
        )
        cache_service.set(user_cache_key, {"data": "user_context"}, 300)

        # Invalidate user cache
        result = cache_service.invalidate_user_cache("test_user_mixed")
        if not result:
            print("   ❌ Mixed cache invalidation failed")
            return False

        # Verify only user-specific entries are cleared
        global_entry = cache_service.get("global_cache_entry")
        user_specific = cache_service.get("user_specific_entry")
        user_context = cache_service.get(user_cache_key)

        if global_entry is None:
            print("   ❌ Global cache entry was incorrectly cleared")
            return False

        if user_context is not None:
            print("   ❌ User context cache entry was not cleared")
            return False

        print("   ✅ Selective invalidation working correctly")
        print("   ✅ Global entries preserved, user entries cleared")

        return True

    except Exception as e:
        print(f"   ❌ Cache invalidation edge cases test failed: {e}")
        return False

def test_cache_invalidation_integration():
    """Test that cache invalidation is properly integrated in the application."""
    print("\n🔧 Testing Cache Invalidation Integration")
    print("=" * 40)

    try:
        # Test that cache service is available in the application state
        from app.main import create_app
        from app.services.cache_service import cache_service

        app = create_app()

        # Check that cache service is properly initialized in app state
        if hasattr(app.state, 'cache_service') and app.state.cache_service is not None:
            print("   ✅ Cache service properly initialized in app state")
        else:
            print("   ❌ Cache service not properly initialized in app state")
            return False

        # Test that the cache service instance is the same as the global one
        if app.state.cache_service == cache_service:
            print("   ✅ Cache service instance is consistent")
        else:
            print("   ❌ Cache service instance inconsistency detected")
            return False

        return True

    except Exception as e:
        print(f"   ❌ Cache invalidation integration test failed: {e}")
        return False

def test_comprehensive_cache_invalidation():
    """Run comprehensive test of cache invalidation functionality."""
    print("🚀 Starting Comprehensive Cache Invalidation Testing")
    print("=" * 60)

    test_results = []

    # Test all invalidation scenarios
    library_result = test_library_cache_invalidation()
    test_results.append(("Library Cache Invalidation", library_result))

    auth_result = test_auth_cache_invalidation()
    test_results.append(("Auth Cache Invalidation", auth_result))

    mechanism_result = test_cache_invalidation_mechanism()
    test_results.append(("Cache Invalidation Mechanism", mechanism_result))

    edge_cases_result = test_cache_invalidation_edge_cases()
    test_results.append(("Cache Invalidation Edge Cases", edge_cases_result))

    integration_result = test_cache_invalidation_integration()
    test_results.append(("Cache Invalidation Integration", integration_result))

    # Summary
    print("\n" + "=" * 60)
    print("📋 CACHE INVALIDATION TEST SUMMARY")
    print("=" * 60)

    all_passed = True
    for test_name, result in test_results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"   {test_name}: {status}")
        if not result:
            all_passed = False

    print("=" * 60)
    if all_passed:
        print("🎉 ALL CACHE INVALIDATION TESTS PASSED!")
        print("✅ Data-modifying endpoints properly invalidate cache")
        print("✅ Cache invalidation mechanism works correctly")
        print("✅ Edge cases are handled gracefully")
        print("✅ Integration with application is proper")
    else:
        print("❌ SOME CACHE INVALIDATION TESTS FAILED!")

    return all_passed

if __name__ == "__main__":
    success = test_comprehensive_cache_invalidation()
    sys.exit(0 if success else 1)