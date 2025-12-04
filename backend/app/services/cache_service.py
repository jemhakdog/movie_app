import json
import logging
from typing import Any, Callable, Optional
from functools import wraps
from fastapi import Request
import redis
import hashlib
from app.config import settings

# Configure logging
logger = logging.getLogger(__name__)

class RedisCacheService:
    """
    Redis-based caching service for the movie app backend.

    Provides methods for caching data with different TTLs based on content type.
    """

    # Cache duration constants
    SHORT_TTL = 300  # 5 minutes for user-specific data
    MEDIUM_TTL = 3600  # 1 hour for trending/search data
    LONG_TTL = 86400  # 24 hours for movie/TV details
    STATIC_TTL = 604800  # 7 days for genres

    def __init__(self):
        """Initialize Redis connection."""
        self.redis_client = None
        self._connect_to_redis()

    def _connect_to_redis(self) -> bool:
        """
        Establish connection to Redis server.

        Returns:
            bool: True if connection successful, False otherwise
        """
        try:
            self.redis_client = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                password=settings.REDIS_PASSWORD,
                db=settings.REDIS_DB,
                decode_responses=True,
                socket_timeout=5,
                health_check_interval=30
            )

            # Test connection
            if self.redis_client.ping():
                logger.info("Successfully connected to Redis")
                return True
            else:
                logger.error("Redis connection failed - ping test failed")
                return False

        except redis.ConnectionError as e:
            logger.error(f"Redis connection error: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error connecting to Redis: {e}")
            return False

    def get(self, key: str) -> Optional[Any]:
        """
        Get cached data by key.

        Args:
            key (str): Cache key

        Returns:
            Optional[Any]: Cached data if exists, None otherwise
        """
        if not self.redis_client:
            logger.warning("Redis client not initialized")
            return None

        try:
            cached_data = self.redis_client.get(key)
            if cached_data:
                logger.debug(f"Cache hit for key: {key}")
                return json.loads(cached_data)
            else:
                logger.debug(f"Cache miss for key: {key}")
                return None
        except redis.RedisError as e:
            logger.error(f"Redis error getting key {key}: {e}")
            return None
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error for key {key}: {e}")
            return None

    def set(self, key: str, value: Any, ttl: int) -> bool:
        """
        Set cached data with TTL.

        Args:
            key (str): Cache key
            value (Any): Data to cache
            ttl (int): Time to live in seconds

        Returns:
            bool: True if set successful, False otherwise
        """
        if not self.redis_client:
            logger.warning("Redis client not initialized")
            return False

        try:
            serialized_value = json.dumps(value)
            result = self.redis_client.setex(key, ttl, serialized_value)
            logger.debug(f"Cache set for key: {key} with TTL: {ttl}")
            return bool(result)
        except redis.RedisError as e:
            logger.error(f"Redis error setting key {key}: {e}")
            return False
        except Exception as e:
            logger.error(f"Error serializing value for key {key}: {e}")
            return False

    def delete(self, key: str) -> bool:
        """
        Delete cached data.

        Args:
            key (str): Cache key

        Returns:
            bool: True if deletion successful, False otherwise
        """
        if not self.redis_client:
            logger.warning("Redis client not initialized")
            return False

        try:
            result = self.redis_client.delete(key)
            logger.debug(f"Cache deleted for key: {key}")
            return bool(result)
        except redis.RedisError as e:
            logger.error(f"Redis error deleting key {key}: {e}")
            return False

    def clear(self) -> bool:
        """
        Clear all cache data.

        Returns:
            bool: True if clear successful, False otherwise
        """
        if not self.redis_client:
            logger.warning("Redis client not initialized")
            return False

        try:
            result = self.redis_client.flushdb()
            logger.info("Cache cleared successfully")
            return bool(result)
        except redis.RedisError as e:
            logger.error(f"Redis error clearing cache: {e}")
            return False

    def invalidate_user_cache(self, user_id: str) -> bool:
        """
        Invalidate all cache entries for a specific user.

        Args:
            user_id (str): User ID to invalidate cache for

        Returns:
            bool: True if invalidation successful, False otherwise
        """
        if not self.redis_client:
            logger.warning("Redis client not initialized")
            return False

        try:
            # Find all keys that contain this user_id
            keys_to_delete = []
            cursor = 0
            while True:
                cursor, keys = self.redis_client.scan(cursor=cursor, match=f"*user_{user_id}*")
                keys_to_delete.extend(keys)
                if cursor == 0:
                    break

            if keys_to_delete:
                result = self.redis_client.delete(*keys_to_delete)
                logger.info(f"Invalidated {len(keys_to_delete)} cache entries for user {user_id}")
                return True
            else:
                logger.debug(f"No cache entries found for user {user_id}")
                return True

        except redis.RedisError as e:
            logger.error(f"Redis error invalidating user cache for user {user_id}: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error invalidating user cache for user {user_id}: {e}")
            return False

    def get_or_set(self, key: str, callback: Callable, ttl: int) -> Any:
        """
        Get cached data or set if not exists.

        Args:
            key (str): Cache key
            callback (Callable): Function to call if cache miss
            ttl (int): Time to live in seconds

        Returns:
            Any: Cached or freshly fetched data
        """
        cached_data = self.get(key)
        if cached_data is not None:
            return cached_data

        # Cache miss - execute callback and cache result
        try:
            fresh_data = callback()
            if fresh_data is not None:
                self.set(key, fresh_data, ttl)
            return fresh_data
        except Exception as e:
            logger.error(f"Error in get_or_set callback for key {key}: {e}")
            return None

    @staticmethod
    def generate_cache_key(endpoint: str, params: dict = None, user_id: str = None) -> str:
        """
        Generate consistent cache key based on endpoint, parameters, and user context.

        Args:
            endpoint (str): API endpoint
            params (dict): Request parameters
            user_id (str): User ID for user-specific caching

        Returns:
            str: Generated cache key
        """
        # Create a consistent hashable string from parameters
        param_str = ""
        if params:
            # Sort parameters for consistent ordering
            sorted_params = sorted(params.items())
            param_str = "&".join(f"{k}={v}" for k, v in sorted_params)

        # Include user context if provided
        user_context = f":user_{user_id}" if user_id else ""

        # Create cache key string
        cache_key_str = f"{endpoint}:{param_str}{user_context}"

        # Generate SHA256 hash for consistent length
        hash_object = hashlib.sha256(cache_key_str.encode())
        return f"cache:{hash_object.hexdigest()}"

def cache_response(ttl: int = RedisCacheService.MEDIUM_TTL):
    """
    Cache decorator for FastAPI endpoints.

    Args:
        ttl (int): Time to live in seconds

    Returns:
        Callable: Decorator function
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(request: Request, *args, **kwargs):
            # Get cache service instance
            cache_service = request.app.state.cache_service

            if not cache_service or not cache_service.redis_client:
                logger.warning("Cache service not available, falling back to original function")
                return await func(request, *args, **kwargs)

            # Generate cache key
            endpoint = request.url.path
            params = dict(request.query_params)
            user_id = getattr(request.state, 'user_id', None)

            cache_key = RedisCacheService.generate_cache_key(endpoint, params, user_id)

            # Try to get cached response
            cached_response = cache_service.get(cache_key)
            if cached_response is not None:
                logger.debug(f"Cache hit for endpoint: {endpoint}")
                return cached_response

            # Cache miss - execute original function
            try:
                response = await func(request, *args, **kwargs)

                # Cache the response if it's successful
                if response and getattr(response, 'status_code', 200) < 400:
                    cache_service.set(cache_key, response, ttl)
                    logger.debug(f"Cached response for endpoint: {endpoint}")

                return response

            except Exception as e:
                logger.error(f"Error in cache_response decorator for {endpoint}: {e}")
                raise

        return wrapper
    return decorator

# Global cache service instance
cache_service = RedisCacheService()