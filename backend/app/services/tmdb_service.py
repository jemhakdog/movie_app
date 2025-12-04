import tmdbsimple as tmdb
from typing import Optional, Dict, Any, List
from app.config import settings
from app.core.exceptions import TMDBException
import logging

# Set up logger
logger = logging.getLogger(__name__)

class TMDBService:
    """Service for interacting with The Movie Database (TMDB) API."""

    def __init__(self):
        """Initialize TMDB service with API key from settings."""
        self.api_key = settings.TMDB_API_KEY
        self.base_url = settings.TMDB_API_URL

        if not self.api_key:
            raise TMDBException("TMDB_API_KEY is not configured")

        tmdb.API_KEY = self.api_key

    def get_trending(self, media_type: str = "all", time_window: str = "day", page: int = 1) -> Dict[str, Any]:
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
            trending = tmdb.Trending()
            response = trending.info(media_type=media_type, time_window=time_window, page=page)
            return self._format_response(response)
        except Exception as e:
            logger.error(f"Error fetching trending content: {str(e)}")
            raise TMDBException(f"Failed to fetch trending content: {str(e)}")

    def get_popular_movies(self, page: int = 1) -> Dict[str, Any]:
        """
        Get popular movies.

        Args:
            page: Page number for pagination

        Returns:
            Dictionary containing popular movies data
        """
        try:
            movies = tmdb.Movies()
            response = movies.popular(page=page)
            return self._format_response(response)
        except Exception as e:
            logger.error(f"Error fetching popular movies: {str(e)}")
            raise TMDBException(f"Failed to fetch popular movies: {str(e)}")

    def get_top_rated_movies(self, page: int = 1) -> Dict[str, Any]:
        """
        Get top rated movies.

        Args:
            page: Page number for pagination

        Returns:
            Dictionary containing top rated movies data
        """
        try:
            movies = tmdb.Movies()
            response = movies.top_rated(page=page)
            return self._format_response(response)
        except Exception as e:
            logger.error(f"Error fetching top rated movies: {str(e)}")
            raise TMDBException(f"Failed to fetch top rated movies: {str(e)}")

    def get_upcoming_movies(self, page: int = 1) -> Dict[str, Any]:
        """
        Get upcoming movies.

        Args:
            page: Page number for pagination

        Returns:
            Dictionary containing upcoming movies data
        """
        try:
            movies = tmdb.Movies()
            response = movies.upcoming(page=page)
            return self._format_response(response)
        except Exception as e:
            logger.error(f"Error fetching upcoming movies: {str(e)}")
            raise TMDBException(f"Failed to fetch upcoming movies: {str(e)}")

    def get_popular_tv(self, region: Optional[str] = None, page: int = 1) -> Dict[str, Any]:
        """
        Get popular TV shows with optional region filtering.

        Args:
            region: Optional region code (e.g., 'KR' for Korean dramas)
            page: Page number for pagination

        Returns:
            Dictionary containing popular TV shows data
        """
        try:
            tv = tmdb.TV()
            response = tv.popular(page=page)
            if region:
                # Filter by region if provided
                response['results'] = [show for show in response.get('results', [])
                                      if show.get('origin_country', [''])[0] == region]
            return self._format_response(response)
        except Exception as e:
            logger.error(f"Error fetching popular TV shows: {str(e)}")
            raise TMDBException(f"Failed to fetch popular TV shows: {str(e)}")

    def get_popular_anime(self, page: int = 1) -> Dict[str, Any]:
        """
        Get popular anime (genre 16 + original language 'ja').

        Args:
            page: Page number for pagination

        Returns:
            Dictionary containing popular anime data
        """
        try:
            # Get anime by filtering for genre 16 (Animation) and Japanese language
            discover = tmdb.Discover()
            response = discover.tv(
                with_genres=16,
                with_original_language="ja",
                sort_by="popularity.desc",
                page=page
            )
            return self._format_response(response)
        except Exception as e:
            logger.error(f"Error fetching popular anime: {str(e)}")
            raise TMDBException(f"Failed to fetch popular anime: {str(e)}")

    def search_media(self, query: str, media_type: str = "multi", page: int = 1) -> Dict[str, Any]:
        """
        Search for movies, TV shows, or both using TMDB search API.

        Args:
            query: Search query term
            media_type: Type of media to search (multi, movie, tv, person)
            page: Page number for pagination

        Returns:
            Dictionary containing search results
        """
        try:
            search = tmdb.Search()

            # Handle different media types with correct tmdbsimple API calls
            if media_type == "movie":
                response = search.movie(query=query, page=page)
            elif media_type == "tv":
                response = search.tv(query=query, page=page)
            elif media_type == "person":
                response = search.person(query=query, page=page)
            elif media_type == "multi" or media_type == "all":
                # For multi search, we need to combine results from different media types
                movie_results = search.movie(query=query, page=page)
                tv_results = search.tv(query=query, page=page)
                person_results = search.person(query=query, page=page)

                # Combine results with type indicators
                combined_results = []
                if movie_results and movie_results.get('results'):
                    for result in movie_results['results']:
                        result['media_type'] = 'movie'
                        combined_results.append(result)
                if tv_results and tv_results.get('results'):
                    for result in tv_results['results']:
                        result['media_type'] = 'tv'
                        combined_results.append(result)
                if person_results and person_results.get('results'):
                    for result in person_results['results']:
                        result['media_type'] = 'person'
                        combined_results.append(result)

                # Create a combined response structure
                response = {
                    'page': page,
                    'results': combined_results,
                    'total_results': len(combined_results),
                    'total_pages': 1  # For multi search, pagination is handled per media type
                }
            else:
                # Default to movie search for unknown types
                response = search.movie(query=query, page=page)

            return self._format_response(response)
        except Exception as e:
            logger.error(f"Error searching TMDB for '{query}': {str(e)}")
            raise TMDBException(f"Failed to search TMDB: {str(e)}")

    def get_genres(self, media_type: str = "movie") -> Dict[str, Any]:
        """
        Get available genres for movies or TV.

        Args:
            media_type: Type of media (movie, tv)

        Returns:
            Dictionary containing genre data
        """
        try:
            genre = tmdb.Genres()
            if media_type == "movie":
                response = genre.movie_list()
            else:
                response = genre.tv_list()
            return self._format_response(response)
        except Exception as e:
            logger.error(f"Error fetching genres for {media_type}: {str(e)}")
            raise TMDBException(f"Failed to fetch genres for {media_type}: {str(e)}")

    def get_movie_details(self, movie_id: int) -> Dict[str, Any]:
        """
        Get full details for a specific movie including cast and similar movies.

        Args:
            movie_id: TMDB movie ID

        Returns:
            Dictionary containing movie details, cast, and similar movies
        """
        try:
            movies = tmdb.Movies(movie_id)
            # Get basic movie details
            movie_details = movies.info()

            # Get cast information
            credits = movies.credits()
            cast = credits.get('cast', [])[:10]  # Limit to top 10 cast members

            # Get similar movies
            similar = movies.similar_movies()
            similar_movies = similar.get('results', [])[:5]  # Limit to top 5 similar movies

            return {
                "details": self._format_response(movie_details),
                "cast": cast,
                "similar_movies": similar_movies
            }
        except Exception as e:
            logger.error(f"Error fetching movie details for ID {movie_id}: {str(e)}")
            raise TMDBException(f"Failed to fetch movie details: {str(e)}")

    def get_movie_credits(self, movie_id: int) -> Dict[str, Any]:
        """
        Get credits (cast and crew) for a specific movie.

        Args:
            movie_id: TMDB movie ID

        Returns:
            Dictionary containing movie credits
        """
        try:
            movies = tmdb.Movies(movie_id)
            return self._format_response(movies.credits())
        except Exception as e:
            logger.error(f"Error fetching credits for movie ID {movie_id}: {str(e)}")
            raise TMDBException(f"Failed to fetch movie credits: {str(e)}")

    def get_movie_similar(self, movie_id: int, page: int = 1) -> Dict[str, Any]:
        """
        Get similar movies for a specific movie.

        Args:
            movie_id: TMDB movie ID
            page: Page number for pagination

        Returns:
            Dictionary containing similar movies
        """
        try:
            movies = tmdb.Movies(movie_id)
            return self._format_response(movies.similar_movies(page=page))
        except Exception as e:
            logger.error(f"Error fetching similar movies for ID {movie_id}: {str(e)}")
            raise TMDBException(f"Failed to fetch similar movies: {str(e)}")

    def get_tv_show_details(self, tv_id: int) -> Dict[str, Any]:
        """
        Get full details for a specific TV show.

        Args:
            tv_id: TMDB TV show ID

        Returns:
            Dictionary containing TV show details
        """
        try:
            tv = tmdb.TV(tv_id)
            tv_details = tv.info()
            return self._format_response(tv_details)
        except Exception as e:
            logger.error(f"Error fetching TV show details for ID {tv_id}: {str(e)}")
            raise TMDBException(f"Failed to fetch TV show details: {str(e)}")

    def get_season_details(self, tv_id: int, season_number: int) -> Dict[str, Any]:
        """
        Get details for a specific season including episode list.

        Args:
            tv_id: TMDB TV show ID
            season_number: Season number

        Returns:
            Dictionary containing season details and episode list
        """
        try:
            tv = tmdb.TV(tv_id)
            season_details = tv.season(season_number=season_number)
            return self._format_response(season_details)
        except Exception as e:
            logger.error(f"Error fetching season {season_number} details for TV ID {tv_id}: {str(e)}")
            raise TMDBException(f"Failed to fetch season details: {str(e)}")

    def get_all_seasons_and_episodes(self, tv_id: int) -> Dict[str, Any]:
        """
        Get all seasons and episodes for a TV show using only the TV ID.

        Args:
            tv_id: TMDB TV show ID

        Returns:
            Dictionary containing all seasons with their episodes
        """
        try:
            tv = tmdb.TV(tv_id)
            # Get basic TV show info to determine available seasons
            tv_info = tv.info()

            # Get all seasons with their episodes
            all_seasons = []
            seasons_data = tv_info.get('seasons', [])

            for season in seasons_data:
                season_number = season.get('season_number')
                if season_number is not None:
                    season_details = tv.season(season_number=season_number)
                    all_seasons.append(self._format_response(season_details))

            return {
                "tv_id": tv_id,
                "tv_name": tv_info.get('name', 'Unknown TV Show'),
                "seasons": all_seasons
            }
        except Exception as e:
            logger.error(f"Error fetching all seasons and episodes for TV ID {tv_id}: {str(e)}")
            raise TMDBException(f"Failed to fetch all seasons and episodes: {str(e)}")

    def _format_response(self, response: Any) -> Dict[str, Any]:
        """
        Format TMDB response to a consistent structure.

        Args:
            response: Raw TMDB API response

        Returns:
            Formatted dictionary with consistent structure
        """
        if hasattr(response, 'to_dict'):
            return response.to_dict()
        elif isinstance(response, dict):
            return response
        else:
            return {"results": response}

# Singleton instance
tmdb_service = TMDBService()