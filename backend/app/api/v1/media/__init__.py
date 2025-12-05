from fastapi import APIRouter, Depends, Query, HTTPException, Request
from typing import Optional, Dict, Any
import tmdbsimple as tmdb
from app.services.tmdb_service import tmdb_service
from app.core.exceptions import TMDBException
from app.core.security import get_current_user
from app.schemas.user import UserRead as User
from app.services.cache_service import cache_response, RedisCacheService

router = APIRouter()

@router.get("/health")
async def health_check():
    return {"status": "healthy", "service": "media"}

@router.get("/movies/{movie_id}")
@cache_response(ttl=RedisCacheService.LONG_TTL)
async def get_movie_details(
    request: Request,
    movie_id: int,
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get full details, cast, and similar movies for a specific Movie ID.

    Args:
        movie_id: TMDB Movie ID
        current_user: Authenticated user

    Returns:
        Dictionary containing movie details, cast, and similar movies
    """
    try:
        result = tmdb_service.get_movie_details(movie_id=movie_id)
        # Extract the details from the nested structure to match frontend expectations
        if isinstance(result, dict) and "details" in result:
            # For backward compatibility, return the details directly
            details = result["details"]
            details["credits"] = {"cast": result.get("cast", [])}
            details["similar"] = {"results": result.get("similar_movies", [])}
            return details
        return result
    except TMDBException as e:
        raise HTTPException(status_code=e.status_code, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch movie details: {str(e)}")

@router.get("/movies/{movie_id}/similar")
@cache_response(ttl=RedisCacheService.LONG_TTL)
async def get_similar_movies(
    request: Request,
    movie_id: int,
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get similar movies for a specific Movie ID.

    Args:
        movie_id: TMDB Movie ID
        current_user: Authenticated user

    Returns:
        Dictionary containing similar movies
    """
    try:
        return tmdb_service.get_movie_similar(movie_id=movie_id)
    except TMDBException as e:
        raise HTTPException(status_code=e.status_code, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch similar movies: {str(e)}")

@router.get("/movies/{movie_id}/credits")
@cache_response(ttl=RedisCacheService.LONG_TTL)
async def get_movie_credits(
    request: Request,
    movie_id: int,
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get cast and crew credits for a specific Movie ID.

    Args:
        movie_id: TMDB Movie ID
        current_user: Authenticated user

    Returns:
        Dictionary containing movie cast and crew
    """
    try:
        return tmdb_service.get_movie_credits(movie_id=movie_id)
    except TMDBException as e:
        raise HTTPException(status_code=e.status_code, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch movie credits: {str(e)}")

@router.get("/tv/{tv_id}")
@cache_response(ttl=RedisCacheService.LONG_TTL)
async def get_tv_show_details(
    request: Request,
    tv_id: int,
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get full details for a specific TV Show.

    Args:
        tv_id: TMDB TV Show ID
        current_user: Authenticated user

    Returns:
        Dictionary containing TV show details
    """
    try:
        return tmdb_service.get_tv_show_details(tv_id=tv_id)
    except TMDBException as e:
        raise HTTPException(status_code=e.status_code, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch TV show details: {str(e)}")

@router.get("/tv/{tv_id}/seasons/{season_number}")
@cache_response(ttl=RedisCacheService.LONG_TTL)
async def get_season_details(
    request: Request,
    tv_id: int,
    season_number: int,
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get details for a specific season (episode list).

    Args:
        tv_id: TMDB TV Show ID
        season_number: Season number
        current_user: Authenticated user

    Returns:
        Dictionary containing season details and episode list
    """
    try:
        return tmdb_service.get_season_details(tv_id=tv_id, season_number=season_number)
    except TMDBException as e:
        raise HTTPException(status_code=e.status_code, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch season details: {str(e)}")

@router.get("/tv/{tv_id}/all-seasons")
@cache_response(ttl=RedisCacheService.LONG_TTL)
async def get_all_seasons_and_episodes(
    request: Request,
    tv_id: int,
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get all seasons and episodes for a TV show using only the TV ID.

    Args:
        tv_id: TMDB TV Show ID
        current_user: Authenticated user

    Returns:
        Dictionary containing all seasons with their episodes
    """
    try:
        return tmdb_service.get_all_seasons_and_episodes(tv_id=tv_id)
    except TMDBException as e:
        raise HTTPException(status_code=e.status_code, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch all seasons and episodes: {str(e)}")