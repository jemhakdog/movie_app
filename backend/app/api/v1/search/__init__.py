from fastapi import APIRouter, Depends, Query, HTTPException, Request
from typing import Optional, Dict, Any
from app.services.tmdb_service import tmdb_service
from app.core.exceptions import TMDBException
from app.core.security import get_current_user
from app.schemas.user import UserRead as User
from app.services.cache_service import cache_response, RedisCacheService

router = APIRouter()

@router.get("/health")
async def health_check():
    return {"status": "healthy", "service": "search"}

@router.get("/")
@cache_response(ttl=RedisCacheService.MEDIUM_TTL)  # 1 hour
async def search_media(
    request: Request,
    query: str = Query(..., min_length=1, description="Search query term"),
    media_type: str = Query("multi", description="Type of media to search (multi, movie, tv, person)"),
    page: int = Query(1, description="Page number for pagination"),
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Search for movies, TV shows, or both using TMDB API.

    Args:
        query: Search query term
        media_type: Type of media to search (multi, movie, tv, person)
        page: Page number for pagination
        current_user: Authenticated user

    Returns:
        Dictionary containing search results from TMDB
    """
    try:
        return tmdb_service.search_media(
            query=query,
            media_type=media_type,
            page=page
        )
    except TMDBException as e:
        print(f"Search failed with TMDB error: {str(e)}")
        raise HTTPException(status_code=e.status_code, detail=str(e))
    except Exception as e:
        print(f"Search failed with error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to search media: {str(e)}")