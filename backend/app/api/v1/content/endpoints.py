from fastapi import APIRouter, Depends, Query, HTTPException, Request
from typing import Optional, Dict, Any
from app.services.tmdb_service import tmdb_service
from app.core.exceptions import TMDBException
from app.core.security import get_current_user
from app.schemas.user import UserRead as User
from app.services.cache_service import cache_response, RedisCacheService

router = APIRouter()

@router.get("/trending")
@cache_response(ttl=RedisCacheService.MEDIUM_TTL)
async def get_trending_content(
    request: Request,
    media_type: str = Query("all", description="Type of media (all, movie, tv, person)"),
    time_window: str = Query("day", description="Time window (day, week)"),
    page: int = Query(1, description="Page number for pagination"),
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get trending movies and TV shows.

    Args:
        media_type: Type of media (all, movie, tv, person)
        time_window: Time window (day, week)
        page: Page number for pagination

    Returns:
        Dictionary containing trending media data
    """
    try:
        return tmdb_service.get_trending(media_type=media_type, time_window=time_window, page=page)
    except TMDBException as e:
        raise HTTPException(status_code=e.status_code, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch trending content: {str(e)}")

@router.get("/movies/popular")
@cache_response(ttl=RedisCacheService.MEDIUM_TTL * 6)  # 6 hours
async def get_popular_movies(
    request: Request,
    page: int = Query(1, description="Page number for pagination"),
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get popular movies.

    Args:
        page: Page number for pagination

    Returns:
        Dictionary containing popular movies data
    """
    try:
        return tmdb_service.get_popular_movies(page=page)
    except TMDBException as e:
        raise HTTPException(status_code=e.status_code, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch popular movies: {str(e)}")

@router.get("/movies/top-rated")
@cache_response(ttl=RedisCacheService.LONG_TTL)  # 24 hours
async def get_top_rated_movies(
    request: Request,
    page: int = Query(1, description="Page number for pagination"),
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get top rated movies.

    Args:
        page: Page number for pagination

    Returns:
        Dictionary containing top rated movies data
    """
    try:
        return tmdb_service.get_top_rated_movies(page=page)
    except TMDBException as e:
        raise HTTPException(status_code=e.status_code, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch top rated movies: {str(e)}")

@router.get("/movies/upcoming")
@cache_response(ttl=RedisCacheService.MEDIUM_TTL * 12)  # 12 hours
async def get_upcoming_movies(
    request: Request,
    page: int = Query(1, description="Page number for pagination"),
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get upcoming movies.

    Args:
        page: Page number for pagination

    Returns:
        Dictionary containing upcoming movies data
    """
    try:
        return tmdb_service.get_upcoming_movies(page=page)
    except TMDBException as e:
        raise HTTPException(status_code=e.status_code, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch upcoming movies: {str(e)}")

@router.get("/tv/popular")
@cache_response(ttl=RedisCacheService.MEDIUM_TTL * 6)  # 6 hours
async def get_popular_tv(
    request: Request,
    region: Optional[str] = Query(None, description="Optional region code (e.g., 'KR' for Korean dramas)"),
    page: int = Query(1, description="Page number for pagination"),
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get popular TV shows with optional region filtering.

    Args:
        region: Optional region code (e.g., 'KR' for Korean dramas)
        page: Page number for pagination

    Returns:
        Dictionary containing popular TV shows data
    """
    try:
        return tmdb_service.get_popular_tv(region=region, page=page)
    except TMDBException as e:
        raise HTTPException(status_code=e.status_code, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch popular TV shows: {str(e)}")

@router.get("/anime/popular")
@cache_response(ttl=RedisCacheService.MEDIUM_TTL * 12)  # 12 hours
async def get_popular_anime(
    request: Request,
    page: int = Query(1, description="Page number for pagination"),
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get popular anime (genre 16 + original language 'ja').

    Args:
        page: Page number for pagination

    Returns:
        Dictionary containing popular anime data
    """
    try:
        return tmdb_service.get_popular_anime(page=page)
    except TMDBException as e:
        raise HTTPException(status_code=e.status_code, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch popular anime: {str(e)}")

@router.get("/genres")
@cache_response(ttl=RedisCacheService.STATIC_TTL)  # 7 days
async def get_genres(
    request: Request,
    media_type: str = Query("movie", description="Type of media (movie, tv)"),
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get available genres for movies or TV.

    Args:
        media_type: Type of media (movie, tv)

    Returns:
        Dictionary containing genre data
    """
    try:
        return tmdb_service.get_genres(media_type=media_type)
    except TMDBException as e:
        raise HTTPException(status_code=e.status_code, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch genres for {media_type}: {str(e)}")