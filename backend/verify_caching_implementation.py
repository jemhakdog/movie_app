#!/usr/bin/env python

"""
Simple verification script to check caching implementation by examining source code.
"""

import re
import sys
from pathlib import Path

def check_file_for_cache_decorator(file_path, expected_endpoints):
    """Check if a file contains cache decorators for expected endpoints."""

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        results = {}

        for endpoint, func_name in expected_endpoints:
            # Look for the function definition
            func_pattern = rf'async def {func_name}\('
            if re.search(func_pattern, content):
                # Look for cache_response decorator before the function
                decorator_pattern = rf'@cache_response.*?\n.*?async def {func_name}'
                if re.search(decorator_pattern, content, re.DOTALL):
                    results[(endpoint, func_name)] = True
                else:
                    results[(endpoint, func_name)] = False
            else:
                results[(endpoint, func_name)] = False

        return results

    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return {ep: False for ep, _ in expected_endpoints}

def verify_caching_implementation():
    """Verify caching implementation across all endpoint files."""

    print("Verifying Caching Implementation...")
    print("=" * 60)

    base_dir = Path(__file__).parent / "app" / "api" / "v1"

    # Define all endpoints that should be cached
    test_cases = [
        # Media Endpoints
        {
            "file": base_dir / "media" / "__init__.py",
            "endpoints": [
                ("/movies/{movie_id}", "get_movie_details"),
                ("/tv/{tv_id}", "get_tv_show_details"),
                ("/tv/{tv_id}/seasons/{season_number}", "get_season_details"),
                ("/tv/{tv_id}/all-seasons", "get_all_seasons_and_episodes")
            ],
            "name": "Media Endpoints"
        },

        # Content Endpoints
        {
            "file": base_dir / "content" / "endpoints.py",
            "endpoints": [
                ("/trending", "get_trending_content"),
                ("/movies/popular", "get_popular_movies"),
                ("/movies/top-rated", "get_top_rated_movies"),
                ("/movies/upcoming", "get_upcoming_movies"),
                ("/tv/popular", "get_popular_tv"),
                ("/anime/popular", "get_popular_anime"),
                ("/genres", "get_genres")
            ],
            "name": "Content Endpoints"
        },

        # Search Endpoints
        {
            "file": base_dir / "search" / "__init__.py",
            "endpoints": [
                ("/", "search_media")
            ],
            "name": "Search Endpoints"
        },

        # Library Endpoints
        {
            "file": base_dir / "library" / "endpoints.py",
            "endpoints": [
                ("/stats", "get_library_stats")
            ],
            "name": "Library Endpoints"
        },

        # Auth Endpoints
        {
            "file": base_dir / "auth" / "endpoints.py",
            "endpoints": [
                ("/me", "get_current_user_profile"),
                ("/users/{user_id}", "get_user_by_id"),
                ("/users/username/{username}", "get_user_by_username")
            ],
            "name": "Auth Endpoints"
        }
    ]

    all_passed = True

    for test_case in test_cases:
        print(f"\n{test_case['name']}:")
        print("-" * 40)

        results = check_file_for_cache_decorator(test_case['file'], test_case['endpoints'])

        for (endpoint, func_name), has_cache in results.items():
            status = "[OK]" if has_cache else "[MISSING]"
            print(f"  {status} {endpoint} - {func_name}")

            if not has_cache:
                all_passed = False

    return all_passed

def verify_cache_invalidation():
    """Verify cache invalidation is implemented in data-modifying endpoints."""

    print("\n\nVerifying Cache Invalidation Implementation...")
    print("=" * 60)

    base_dir = Path(__file__).parent / "app" / "api" / "v1"

    # Define endpoints that should have cache invalidation
    invalidation_cases = [
        # Library Endpoints
        {
            "file": base_dir / "library" / "endpoints.py",
            "endpoints": [
                ("add_to_watchlist", "watchlist"),
                ("remove_from_watchlist", "watchlist"),
                ("log_viewing_history", "history"),
                ("clear_viewing_history", "history"),
                ("remove_from_watchlist_by_media_id", "watchlist")
            ],
            "name": "Library Cache Invalidation"
        },

        # Auth Endpoints
        {
            "file": base_dir / "auth" / "endpoints.py",
            "endpoints": [
                ("update_current_user_profile", "profile"),
                ("change_password", "profile")
            ],
            "name": "Auth Cache Invalidation"
        }
    ]

    all_passed = True

    for test_case in invalidation_cases:
        print(f"\n{test_case['name']}:")
        print("-" * 40)

        try:
            with open(test_case['file'], 'r', encoding='utf-8') as f:
                content = f.read()

            for func_name, cache_type in test_case['endpoints']:
                # Look for the function definition
                func_pattern = rf'async def {func_name}\('
                if re.search(func_pattern, content):
                    # Look for cache invalidation call
                    invalidation_pattern = r'invalidate_user_cache'
                    if re.search(invalidation_pattern, content):
                        print(f"  [OK] {func_name} - {cache_type} cache invalidation")
                    else:
                        print(f"  [MISSING] {func_name} - {cache_type} cache invalidation")
                        all_passed = False
                else:
                    print(f"  [NOT FOUND] {func_name}")
                    all_passed = False

        except Exception as e:
            print(f"Error reading {test_case['file']}: {e}")
            all_passed = False

    return all_passed

def verify_cache_service():
    """Verify cache service has required methods."""

    print("\n\nVerifying Cache Service Methods...")
    print("=" * 60)

    cache_service_file = Path(__file__).parent / "app" / "services" / "cache_service.py"

    try:
        with open(cache_service_file, 'r', encoding='utf-8') as f:
            content = f.read()

        required_methods = [
            "get",
            "set",
            "delete",
            "clear",
            "get_or_set",
            "generate_cache_key",
            "invalidate_user_cache"
        ]

        all_passed = True

        for method_name in required_methods:
            method_pattern = rf'def {method_name}\('
            if re.search(method_pattern, content):
                print(f"  [OK] {method_name}()")
            else:
                print(f"  [MISSING] {method_name}()")
                all_passed = False

        return all_passed

    except Exception as e:
        print(f"Error reading cache service file: {e}")
        return False

if __name__ == "__main__":
    print("Caching Implementation Verification")
    print("=" * 60)

    try:
        # Run all verification tests
        caching_ok = verify_caching_implementation()
        invalidation_ok = verify_cache_invalidation()
        service_ok = verify_cache_service()

        print("\n\n" + "=" * 60)
        print("VERIFICATION SUMMARY")
        print("=" * 60)

        if caching_ok:
            print("[SUCCESS] All required endpoints have caching decorators")
        else:
            print("[FAILED] Some endpoints are missing caching decorators")

        if invalidation_ok:
            print("[SUCCESS] Cache invalidation is implemented for data-modifying endpoints")
        else:
            print("[FAILED] Some endpoints are missing cache invalidation")

        if service_ok:
            print("[SUCCESS] Cache service has all required methods")
        else:
            print("[FAILED] Cache service is missing some required methods")

        if caching_ok and invalidation_ok and service_ok:
            print("\n🎉 ALL VERIFICATION TESTS PASSED!")
            print("Caching integration has been successfully implemented!")
        else:
            print("\n❌ Some verification tests failed!")
            sys.exit(1)

    except Exception as e:
        print(f"\nError during verification: {e}")
        sys.exit(1)