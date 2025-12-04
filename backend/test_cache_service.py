#!/usr/bin/env python3
"""
Comprehensive test script for Redis cache service core functionality.
Tests all cache operations, TTL behavior, key generation, and error handling.
"""

import sys
import os
import time
import json
from pathlib import Path
from typing import Any, Dict, Optional

# Add the project root to Python path
project_root = Path(__file__).parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

def test_cache_service_core_functionality():
    """
    Test Redis cache service core functionality including:
    - Connection and initialization
    - Basic cache operations (get/set/delete)
    - TTL expiration behavior
    - Cache key generation consistency
    - Error handling and graceful degradation
    """
    print("Testing Cache Service Core Functionality")
    print("=" * 60)

    try:
        from app.services.cache_service import RedisCacheService
        from app.config import settings

        # Test 1: Cache Service Initialization
        print("1. Testing Cache Service Initialization...")
        cache_service = RedisCacheService()

        if not cache_service.redis_client:
            print("   ❌ Cache service failed to initialize (Redis not running)")
            return False

        print("   ✅ Cache service initialized successfully")
        print(f"   Redis connection: {settings.REDIS_HOST}:{settings.REDIS_PORT}")

        # Test 2: Basic Cache Operations
        print("\n2️⃣ Testing Basic Cache Operations...")

        # Test data with different types
        test_cases = [
            ("string_data", "Hello, Cache World!"),
            ("number_data", 42),
            ("float_data", 3.14159),
            ("list_data", [1, 2, 3, "test"]),
            ("dict_data", {"key": "value", "nested": {"data": "works"}}),
            ("bool_data", True),
            ("null_data", None)
        ]

        for key, value in test_cases:
            # Test set operation
            set_result = cache_service.set(key, value, 60)
            if not set_result:
                print(f"   ❌ Cache set failed for {key}")
                return False

            # Test get operation
            cached_value = cache_service.get(key)
            if cached_value != value:
                print(f"   ❌ Cache get failed for {key} - expected {value}, got {cached_value}")
                return False

            print(f"   ✅ Cache set/get successful for {key} (type: {type(value).__name__})")

            # Test delete operation
            delete_result = cache_service.delete(key)
            if not delete_result:
                print(f"   ❌ Cache delete failed for {key}")
                return False

            # Verify deletion
            deleted_value = cache_service.get(key)
            if deleted_value is not None:
                print(f"   ❌ Cache deletion verification failed for {key}")
                return False

        print("   ✅ All basic cache operations successful")

        # Test 3: TTL Expiration Behavior
        print("\n3️⃣ Testing TTL Expiration Behavior...")

        # Set data with short TTL (2 seconds)
        ttl_test_key = "ttl_test_key"
        ttl_test_value = {"message": "This should expire", "timestamp": time.time()}
        ttl_result = cache_service.set(ttl_test_key, ttl_test_value, 2)

        if not ttl_result:
            print("   ❌ Failed to set TTL test data")
            return False

        # Verify data exists immediately after setting
        immediate_value = cache_service.get(ttl_test_key)
        if immediate_value != ttl_test_value:
            print("   ❌ TTL test data not found immediately after setting")
            return False

        print("   ✅ TTL test data set successfully, waiting for expiration...")

        # Wait for expiration (3 seconds to be safe)
        time.sleep(3)

        # Verify data is expired
        expired_value = cache_service.get(ttl_test_key)
        if expired_value is not None:
            print("   ❌ TTL expiration failed - data still exists after TTL")
            return False

        print("   ✅ TTL expiration behavior working correctly")

        # Test 4: Cache Key Generation Consistency
        print("\n4️⃣ Testing Cache Key Generation Consistency...")

        # Test consistent key generation
        key1 = RedisCacheService.generate_cache_key(
            endpoint="/api/v1/movies",
            params={"page": 1, "genre": "action"},
            user_id="user123"
        )

        key2 = RedisCacheService.generate_cache_key(
            endpoint="/api/v1/movies",
            params={"page": 1, "genre": "action"},
            user_id="user123"
        )

        key3 = RedisCacheService.generate_cache_key(
            endpoint="/api/v1/movies",
            params={"genre": "action", "page": 1},  # Different param order
            user_id="user123"
        )

        if key1 != key2 or key1 != key3:
            print("   ❌ Cache key generation not consistent")
            print(f"   Key1: {key1}")
            print(f"   Key2: {key2}")
            print(f"   Key3: {key3}")
            return False

        print("   ✅ Cache key generation is consistent")

        # Test different parameters produce different keys
        key4 = RedisCacheService.generate_cache_key(
            endpoint="/api/v1/movies",
            params={"page": 2, "genre": "action"},  # Different page
            user_id="user123"
        )

        key5 = RedisCacheService.generate_cache_key(
            endpoint="/api/v1/movies",
            params={"page": 1, "genre": "comedy"},  # Different genre
            user_id="user123"
        )

        key6 = RedisCacheService.generate_cache_key(
            endpoint="/api/v1/movies",
            params={"page": 1, "genre": "action"},
            user_id="user456"  # Different user
        )

        if key1 == key4 or key1 == key5 or key1 == key6:
            print("   ❌ Cache key generation not sensitive to parameter changes")
            return False

        print("   ✅ Cache key generation properly distinguishes different parameters")

        # Test 5: get_or_set Functionality
        print("\n5️⃣ Testing get_or_set Functionality...")

        callback_called = False

        def test_callback():
            nonlocal callback_called
            callback_called = True
            return {"callback": "data", "success": True}

        # First call - should execute callback and cache result
        result1 = cache_service.get_or_set("get_or_set_test", test_callback, 60)
        expected_result = {"callback": "data", "success": True}

        if result1 != expected_result:
            print("   ❌ get_or_set first call failed")
            return False

        if not callback_called:
            print("   ❌ get_or_set callback was not executed on first call")
            return False

        print("   ✅ get_or_set first call successful (callback executed)")

        # Second call - should return cached data without calling callback
        callback_called = False
        result2 = cache_service.get_or_set("get_or_set_test", test_callback, 60)

        if result2 != expected_result:
            print("   ❌ get_or_set second call failed")
            return False

        if callback_called:
            print("   ❌ get_or_set callback was executed on second call (should use cache)")
            return False

        print("   ✅ get_or_set second call successful (used cache)")

        # Test 6: Cache Invalidation
        print("\n6️⃣ Testing Cache Invalidation...")

        # Set some test data with user context
        user_test_key1 = RedisCacheService.generate_cache_key(
            endpoint="/api/v1/user/profile",
            user_id="test_user_123"
        )

        user_test_key2 = RedisCacheService.generate_cache_key(
            endpoint="/api/v1/user/watchlist",
            user_id="test_user_123"
        )

        user_test_key3 = RedisCacheService.generate_cache_key(
            endpoint="/api/v1/user/history",
            user_id="test_user_123"
        )

        # Set test data
        cache_service.set(user_test_key1, {"profile": "data1"}, 300)
        cache_service.set(user_test_key2, {"watchlist": "data2"}, 300)
        cache_service.set(user_test_key3, {"history": "data3"}, 300)

        # Verify data exists
        if (cache_service.get(user_test_key1) is None or
            cache_service.get(user_test_key2) is None or
            cache_service.get(user_test_key3) is None):
            print("   ❌ Failed to set test data for invalidation test")
            return False

        print("   ✅ Test data set for cache invalidation")

        # Invalidate user cache
        invalidation_result = cache_service.invalidate_user_cache("test_user_123")
        if not invalidation_result:
            print("   ❌ User cache invalidation failed")
            return False

        print("   ✅ User cache invalidation successful")

        # Verify all user-specific cache entries are cleared
        if (cache_service.get(user_test_key1) is not None or
            cache_service.get(user_test_key2) is not None or
            cache_service.get(user_test_key3) is not None):
            print("   ❌ Cache invalidation verification failed - some entries still exist")
            return False

        print("   ✅ Cache invalidation verification successful")

        # Test 7: Error Handling and Graceful Degradation
        print("\n7️⃣ Testing Error Handling and Graceful Degradation...")

        # Test with invalid JSON data
        try:
            cache_service.set("invalid_json_test", "not valid json", 60)
            print("   ❌ Should have failed with invalid JSON data")
            return False
        except:
            print("   ✅ Properly handled invalid JSON data")

        # Test cache operations when Redis is unavailable (simulate by setting client to None)
        original_client = cache_service.redis_client
        cache_service.redis_client = None

        # These should all fail gracefully
        if cache_service.get("any_key") is not None:
            print("   ❌ Graceful degradation failed for get operation")
            return False

        if cache_service.set("any_key", {"data": "test"}, 60):
            print("   ❌ Graceful degradation failed for set operation")
            return False

        if cache_service.delete("any_key"):
            print("   ❌ Graceful degradation failed for delete operation")
            return False

        print("   ✅ Graceful degradation working correctly")

        # Restore original client
        cache_service.redis_client = original_client

        # Test 8: Cache Clear Functionality
        print("\n8️⃣ Testing Cache Clear Functionality...")

        # Set some test data
        cache_service.set("clear_test_1", {"data": "test1"}, 300)
        cache_service.set("clear_test_2", {"data": "test2"}, 300)

        # Verify data exists
        if cache_service.get("clear_test_1") is None or cache_service.get("clear_test_2") is None:
            print("   ❌ Failed to set test data for clear test")
            return False

        # Clear cache
        clear_result = cache_service.clear()
        if not clear_result:
            print("   ❌ Cache clear operation failed")
            return False

        # Verify cache is cleared
        if cache_service.get("clear_test_1") is not None or cache_service.get("clear_test_2") is not None:
            print("   ❌ Cache clear verification failed")
            return False

        print("   ✅ Cache clear functionality working correctly")

        print("\nAll Cache Service Core Functionality Tests Passed!")
        return True

    except Exception as e:
        print(f"\n❌ Cache service test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_cache_ttl_constants():
    """Test that TTL constants are properly defined."""
    print("\n📊 Testing Cache TTL Constants...")
    print("=" * 40)

    try:
        from app.services.cache_service import RedisCacheService

        ttl_constants = {
            "SHORT_TTL": RedisCacheService.SHORT_TTL,
            "MEDIUM_TTL": RedisCacheService.MEDIUM_TTL,
            "LONG_TTL": RedisCacheService.LONG_TTL,
            "STATIC_TTL": RedisCacheService.STATIC_TTL
        }

        expected_values = {
            "SHORT_TTL": 300,      # 5 minutes
            "MEDIUM_TTL": 3600,    # 1 hour
            "LONG_TTL": 86400,     # 24 hours
            "STATIC_TTL": 604800   # 7 days
        }

        all_correct = True
        for name, expected in expected_values.items():
            actual = ttl_constants[name]
            if actual == expected:
                print(f"   ✅ {name}: {actual} seconds ({expected//3600} hours)")
            else:
                print(f"   ❌ {name}: expected {expected}, got {actual}")
                all_correct = False

        if all_correct:
            print("\n🎉 All TTL constants are correctly defined!")
            return True
        else:
            print("\n❌ Some TTL constants are incorrect!")
            return False

    except Exception as e:
        print(f"\n❌ TTL constants test failed with error: {e}")
        return False

def test_cache_performance():
    """Test cache performance with bulk operations."""
    print("\n⚡ Testing Cache Performance...")
    print("=" * 35)

    try:
        from app.services.cache_service import RedisCacheService
        import time

        cache_service = RedisCacheService()
        if not cache_service.redis_client:
            print("   ⚠️  Skipping performance test - Redis not available")
            return True

        # Test bulk operations
        num_operations = 100
        test_data = [{"id": i, "value": f"test_value_{i}"} for i in range(num_operations)]

        print(f"   Testing {num_operations} cache operations...")

        # Time set operations
        start_time = time.time()
        for i, data in enumerate(test_data):
            cache_service.set(f"perf_test_{i}", data, 60)
        set_duration = time.time() - start_time

        # Time get operations
        start_time = time.time()
        for i in range(num_operations):
            cache_service.get(f"perf_test_{i}")
        get_duration = time.time() - start_time

        # Time delete operations
        start_time = time.time()
        for i in range(num_operations):
            cache_service.delete(f"perf_test_{i}")
        delete_duration = time.time() - start_time

        print(f"   ✅ Set {num_operations} items: {set_duration:.3f}s ({num_operations/set_duration:.1f} ops/sec)")
        print(f"   ✅ Get {num_operations} items: {get_duration:.3f}s ({num_operations/get_duration:.1f} ops/sec)")
        print(f"   ✅ Delete {num_operations} items: {delete_duration:.3f}s ({num_operations/delete_duration:.1f} ops/sec)")

        # Performance thresholds (very generous)
        if set_duration > 5.0 or get_duration > 2.0 or delete_duration > 3.0:
            print("   ⚠️  Performance seems slower than expected")
            return False

        print("\n🎉 Cache performance test completed successfully!")
        return True

    except Exception as e:
        print(f"\n❌ Cache performance test failed with error: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Starting Comprehensive Cache Service Testing...")
    print("=" * 60)

    # Run all tests
    test_results = []

    # Core functionality test
    core_result = test_cache_service_core_functionality()
    test_results.append(("Core Functionality", core_result))

    # TTL constants test
    ttl_result = test_cache_ttl_constants()
    test_results.append(("TTL Constants", ttl_result))

    # Performance test
    perf_result = test_cache_performance()
    test_results.append(("Performance", perf_result))

    # Summary
    print("\n" + "=" * 60)
    print("📋 TEST SUMMARY")
    print("=" * 60)

    all_passed = True
    for test_name, result in test_results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"   {test_name}: {status}")
        if not result:
            all_passed = False

    print("=" * 60)
    if all_passed:
        print("🎉 ALL TESTS PASSED! Cache service is working correctly.")
        sys.exit(0)
    else:
        print("❌ SOME TESTS FAILED! Please check the implementation.")
        sys.exit(1)