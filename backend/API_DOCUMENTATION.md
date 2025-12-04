# Media API Documentation

## Table of Contents

1. [Introduction](#introduction)
2. [API Overview](#api-overview)
3. [Authentication](#authentication)
4. [Endpoints](#endpoints)
   - [Auth Endpoints](#auth-endpoints)
   - [Content Endpoints](#content-endpoints)
   - [Library Endpoints](#library-endpoints)
   - [Media Endpoints](#media-endpoints)
   - [Search Endpoints](#search-endpoints)
5. [Error Handling](#error-handling)
6. [Environment Setup](#environment-setup)
7. [Configuration](#configuration)
8. [Usage Examples](#usage-examples)

## Introduction

The Media API is a comprehensive FastAPI application for media content management. It provides endpoints for user authentication, content discovery, library management, and media information retrieval.

## API Overview

- **Base URL**: `http://localhost:8000`
- **API Version**: v1
- **API Prefix**: `/api/v1`
- **Documentation URLs**:
  - Swagger UI: `/api/docs`
  - ReDoc: `/api/redoc`
  - OpenAPI JSON: `/api/openapi.json`

## Authentication

The API uses JWT (JSON Web Token) authentication for most endpoints. Users must first register and login to obtain access tokens.

### Authentication Flow

1. **Register**: Create a new user account
2. **Login**: Authenticate with username/password to get JWT tokens
3. **Use Tokens**: Include the access token in the `Authorization` header for authenticated requests
4. **Refresh Tokens**: Use refresh tokens to get new access tokens when they expire

### Token Usage

Include the access token in requests:

```bash
Authorization: Bearer {access_token}
```

## Endpoints

### Auth Endpoints

**Base Path**: `/api/v1/auth`

#### 1. Register User
- **Endpoint**: `POST /api/v1/auth/register`
- **Description**: Register a new user
- **Authentication**: None
- **Request Body**:
  ```json
  {
    "username": "string",
    "email": "string",
    "full_name": "string (optional)",
    "password": "string"
  }
  ```
- **Response**: User data with JWT tokens
- **Status Code**: 201 Created

#### 2. Login User
- **Endpoint**: `POST /api/v1/auth/login`
- **Description**: Authenticate user and return JWT tokens
- **Authentication**: None
- **Request Body**:
  ```json
  {
    "username": "string",
    "password": "string"
  }
  ```
- **Response**:
  ```json
  {
    "access_token": "string",
    "token_type": "bearer"
  }
  ```
- **Status Code**: 200 OK

#### 3. Get Current User Profile
- **Endpoint**: `GET /api/v1/auth/me`
- **Description**: Get current user profile
- **Authentication**: Required
- **Response**: User data
- **Status Code**: 200 OK

#### 4. Update Current User Profile
- **Endpoint**: `PUT /api/v1/auth/me`
- **Description**: Update current user profile
- **Authentication**: Required
- **Request Body**:
  ```json
  {
    "username": "string (optional)",
    "email": "string (optional)",
    "full_name": "string (optional)"
  }
  ```
- **Response**: Updated user data
- **Status Code**: 200 OK

#### 5. Change Password
- **Endpoint**: `PUT /api/v1/auth/password`
- **Description**: Change user password
- **Authentication**: Required
- **Request Body**:
  ```json
  {
    "current_password": "string",
    "new_password": "string"
  }
  ```
- **Response**: Updated user data
- **Status Code**: 200 OK

#### 6. Delete Current User
- **Endpoint**: `DELETE /api/v1/auth/me`
- **Description**: Delete current user account
- **Authentication**: Required
- **Status Code**: 204 No Content

#### 7. Refresh Tokens
- **Endpoint**: `POST /api/v1/auth/refresh`
- **Description**: Refresh access token using refresh token
- **Authentication**: None
- **Request Body**:
  ```json
  {
    "refresh_token": "string"
  }
  ```
- **Response**: New JWT tokens
- **Status Code**: 200 OK

#### 8. Get User by ID (Admin)
- **Endpoint**: `GET /api/v1/auth/users/{user_id}`
- **Description**: Get user by ID (admin only)
- **Authentication**: Required (Admin)
- **Response**: User data
- **Status Code**: 200 OK

#### 9. Get User by Username (Admin)
- **Endpoint**: `GET /api/v1/auth/users/username/{username}`
- **Description**: Get user by username (admin only)
- **Authentication**: Required (Admin)
- **Response**: User data
- **Status Code**: 200 OK

### Content Endpoints

**Base Path**: `/api/v1/content`

#### 1. Get Trending Content
- **Endpoint**: `GET /api/v1/content/trending`
- **Description**: Get trending movies and TV shows
- **Authentication**: Required
- **Query Parameters**:
  - `media_type`: Type of media (all, movie, tv, person) - default: "all"
  - `time_window`: Time window (day, week) - default: "day"
  - `page`: Page number for pagination - default: 1
- **Response**: Dictionary containing trending media data
- **Status Code**: 200 OK

#### 2. Get Popular Movies
- **Endpoint**: `GET /api/v1/content/movies/popular`
- **Description**: Get popular movies
- **Authentication**: Required
- **Query Parameters**:
  - `page`: Page number for pagination - default: 1
- **Response**: Dictionary containing popular movies data
- **Status Code**: 200 OK

#### 3. Get Top Rated Movies
- **Endpoint**: `GET /api/v1/content/movies/top-rated`
- **Description**: Get top rated movies
- **Authentication**: Required
- **Query Parameters**:
  - `page`: Page number for pagination - default: 1
- **Response**: Dictionary containing top rated movies data
- **Status Code**: 200 OK

#### 4. Get Upcoming Movies
- **Endpoint**: `GET /api/v1/content/movies/upcoming`
- **Description**: Get upcoming movies
- **Authentication**: Required
- **Query Parameters**:
  - `page`: Page number for pagination - default: 1
- **Response**: Dictionary containing upcoming movies data
- **Status Code**: 200 OK

#### 5. Get Popular TV Shows
- **Endpoint**: `GET /api/v1/content/tv/popular`
- **Description**: Get popular TV shows with optional region filtering
- **Authentication**: Required
- **Query Parameters**:
  - `region`: Optional region code (e.g., 'KR' for Korean dramas)
  - `page`: Page number for pagination - default: 1
- **Response**: Dictionary containing popular TV shows data
- **Status Code**: 200 OK

#### 6. Get Popular Anime
- **Endpoint**: `GET /api/v1/content/anime/popular`
- **Description**: Get popular anime (genre 16 + original language 'ja')
- **Authentication**: Required
- **Query Parameters**:
  - `page`: Page number for pagination - default: 1
- **Response**: Dictionary containing popular anime data
- **Status Code**: 200 OK

#### 7. Get Genres
- **Endpoint**: `GET /api/v1/content/genres`
- **Description**: Get available genres for movies or TV
- **Authentication**: Required
- **Query Parameters**:
  - `media_type`: Type of media (movie, tv) - default: "movie"
- **Response**: Dictionary containing genre data
- **Status Code**: 200 OK

### Library Endpoints

**Base Path**: `/api/v1/library`

#### 1. Get Watchlist
- **Endpoint**: `GET /api/v1/library/watchlist`
- **Description**: Get the user's saved watchlist
- **Authentication**: Required
- **Response**: List of watchlist items
- **Status Code**: 200 OK

#### 2. Add to Watchlist
- **Endpoint**: `POST /api/v1/library/watchlist`
- **Description**: Add a movie/show to the watchlist
- **Authentication**: Required
- **Request Body**:
  ```json
  {
    "media_id": "integer",
    "media_type": "string",
    "title": "string",
    "poster_path": "string (optional)",
    "overview": "string (optional)",
    "release_date": "string (optional)"
  }
  ```
- **Response**: Created watchlist item
- **Status Code**: 201 Created

#### 3. Remove from Watchlist
- **Endpoint**: `DELETE /api/v1/library/watchlist/{item_id}`
- **Description**: Remove an item from the watchlist
- **Authentication**: Required
- **Status Code**: 204 No Content

#### 4. Get Viewing History
- **Endpoint**: `GET /api/v1/library/history`
- **Description**: Get user's viewing history
- **Authentication**: Required
- **Query Parameters**:
  - `limit`: Maximum number of history items to return - default: 100
- **Response**: List of viewing history items
- **Status Code**: 200 OK

#### 5. Log Viewing History
- **Endpoint**: `POST /api/v1/library/history`
- **Description**: Log that a user watched an item
- **Authentication**: Required
- **Request Body**:
  ```json
  {
    "media_id": "integer",
    "media_type": "string",
    "title": "string",
    "poster_path": "string (optional)",
    "overview": "string (optional)",
    "release_date": "string (optional)",
    "duration_watched": "integer (optional)",
    "is_completed": "boolean",
    "extra_data": "object (optional)"
  }
  ```
- **Response**: Created viewing history item
- **Status Code**: 201 Created

#### 6. Clear Viewing History
- **Endpoint**: `DELETE /api/v1/library/history`
- **Description**: Clear viewing history
- **Authentication**: Required
- **Status Code**: 204 No Content

#### 7. Get Library Stats
- **Endpoint**: `GET /api/v1/library/stats`
- **Description**: Get statistics about user's library
- **Authentication**: Required
- **Response**:
  ```json
  {
    "watchlist_count": "integer",
    "history_count": "integer",
    "total_watch_time": "integer",
    "completed_items": "integer"
  }
  ```
- **Status Code**: 200 OK

#### 8. Remove from Watchlist by Media ID
- **Endpoint**: `DELETE /api/v1/library/watchlist/media/{media_id}`
- **Description**: Remove an item from watchlist by media ID and type
- **Authentication**: Required
- **Query Parameters**:
  - `media_type`: Type of media (movie, tv, etc.)
- **Status Code**: 204 No Content

### Media Endpoints

**Base Path**: `/api/v1/media`

#### 1. Health Check
- **Endpoint**: `GET /api/v1/media/health`
- **Description**: Check media service health
- **Authentication**: None
- **Response**:
  ```json
  {
    "status": "healthy",
    "service": "media"
  }
  ```
- **Status Code**: 200 OK

#### 2. Get Movie Details
- **Endpoint**: `GET /api/v1/media/movies/{movie_id}`
- **Description**: Get full details, cast, and similar movies for a specific Movie ID
- **Authentication**: Required
- **Response**: Dictionary containing movie details, cast, and similar movies
- **Status Code**: 200 OK

#### 3. Get TV Show Details
- **Endpoint**: `GET /api/v1/media/tv/{tv_id}`
- **Description**: Get full details for a specific TV Show
- **Authentication**: Required
- **Response**: Dictionary containing TV show details
- **Status Code**: 200 OK

#### 4. Get Season Details
- **Endpoint**: `GET /api/v1/media/tv/{tv_id}/seasons/{season_number}`
- **Description**: Get details for a specific season (episode list)
- **Authentication**: Required
- **Response**: Dictionary containing season details and episode list
- **Status Code**: 200 OK

### Search Endpoints

**Base Path**: `/api/v1/search`

#### 1. Health Check
- **Endpoint**: `GET /api/v1/search/health`
- **Description**: Check search service health
- **Authentication**: None
- **Response**:
  ```json
  {
    "status": "healthy",
    "service": "search"
  }
  ```
- **Status Code**: 200 OK

#### 2. Search Media
- **Endpoint**: `GET /api/v1/search/`
- **Description**: Search for movies, TV shows, or both using TMDB API
- **Authentication**: Required
- **Query Parameters**:
  - `query`: Search query term (required)
  - `media_type`: Type of media to search (multi, movie, tv, person) - default: "multi"
  - `page`: Page number for pagination - default: 1
- **Response**: Dictionary containing search results from TMDB
- **Status Code**: 200 OK

## Error Handling

The API uses standard HTTP status codes and provides detailed error messages in JSON format.

### Common Error Responses

#### 400 Bad Request
```json
{
  "detail": "Invalid request parameters"
}
```

#### 401 Unauthorized
```json
{
  "detail": "Invalid username or password"
}
```

#### 403 Forbidden
```json
{
  "detail": "Admin access required"
}
```

#### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

#### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

## Environment Setup

### Prerequisites
- Python 3.8+
- PostgreSQL
- Redis (optional for caching)

### Installation

1. Clone the repository
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables by copying `.env.example` to `.env` and updating the values.

**Note**: This project uses `passlib==1.7.4` and `bcrypt==4.0.1` for password hashing. These specific versions are compatible and resolve known dependency conflicts. Do not upgrade these packages separately as it may cause version incompatibility issues.

## Configuration

### Environment Variables

Create a `.env` file based on `.env.example`:

```env
# Database Configuration
DATABASE_URL=postgresql+asyncpg://username:password@localhost:5432/media_db
SYNC_DATABASE_URL=postgresql+psycopg2://username:password@localhost:5432/media_db

# JWT Configuration
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# API Configuration
API_V1_STR=/api/v1
DEBUG=True

# Security
CORS_ORIGINS=["http://localhost", "http://localhost:8000", "http://localhost:3000"]
CORS_METHODS=["GET", "POST", "PUT", "PATCH", "DELETE"]
CORS_HEADERS=["*"]

# Media Storage
MEDIA_STORAGE_PATH=./media
MAX_UPLOAD_SIZE=10485760  # 10MB

# Logging
LOG_LEVEL=info
LOG_FILE=app.log

# TMDB Configuration
TMDB_API_KEY=your-tmdb-api-key-here
TMDB_API_URL=https://api.themoviedb.org/3
```

### Database Setup

1. Create a PostgreSQL database
2. Run database migrations:
   ```bash
   alembic upgrade head
   ```

## Usage Examples

### cURL Examples

#### Register User
```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "securepassword123"
  }'
```

#### Login User
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "securepassword123"
  }'
```

#### Get Trending Content
```bash
curl -X GET "http://localhost:8000/api/v1/content/trending?media_type=movie&time_window=day" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

#### Add to Watchlist
```bash
curl -X POST "http://localhost:8000/api/v1/library/watchlist" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "media_id": 12345,
    "media_type": "movie",
    "title": "The Shawshank Redemption",
    "poster_path": "/poster.jpg",
    "overview": "Two imprisoned men bond over a number of years...",
    "release_date": "1994-09-23"
  }'
```

#### Search Media
```bash
curl -X GET "http://localhost:8000/api/v1/search/?query=batman&media_type=movie" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

#### Get Movie Details
```bash
curl -X GET "http://localhost:8000/api/v1/media/movies/12345" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Python Examples

#### Using the API with Python Requests

```python
import requests

# Base URL
BASE_URL = "http://localhost:8000/api/v1"

# Login to get access token
login_data = {
    "username": "testuser",
    "password": "securepassword123"
}

response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
tokens = response.json()
access_token = tokens["access_token"]

# Use the access token for authenticated requests
headers = {
    "Authorization": f"Bearer {access_token}"
}

# Get trending movies
trending_response = requests.get(
    f"{BASE_URL}/content/trending",
    params={"media_type": "movie", "time_window": "day"},
    headers=headers
)

print(trending_response.json())

# Add to watchlist
watchlist_data = {
    "media_id": 12345,
    "media_type": "movie",
    "title": "The Shawshank Redemption",
    "poster_path": "/poster.jpg",
    "overview": "Two imprisoned men bond over a number of years...",
    "release_date": "1994-09-23"
}

watchlist_response = requests.post(
    f"{BASE_URL}/library/watchlist",
    json=watchlist_data,
    headers=headers
)

print(watchlist_response.json())
```

## Response Formats

### User Response
```json
{
  "id": 1,
  "username": "testuser",
  "email": "test@example.com",
  "full_name": "Test User",
  "is_active": true,
  "is_superuser": false,
  "created_at": "2023-01-01T00:00:00",
  "updated_at": "2023-01-01T00:00:00",
  "last_login": "2023-01-01T00:00:00"
}
```

### Watchlist Item Response
```json
{
  "id": 1,
  "user_id": 1,
  "media_id": 12345,
  "media_type": "movie",
  "title": "The Shawshank Redemption",
  "poster_path": "/poster.jpg",
  "overview": "Two imprisoned men bond over a number of years...",
  "release_date": "1994-09-23",
  "added_at": "2023-01-01T00:00:00",
  "created_at": "2023-01-01T00:00:00",
  "updated_at": "2023-01-01T00:00:00"
}
```

### Library Stats Response
```json
{
  "watchlist_count": 5,
  "history_count": 20,
  "total_watch_time": 7200,
  "completed_items": 15
}
```

## Running the Application

### Development
```bash
uvicorn app.main:app --reload
```

### Production
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Using Gunicorn (for production)
```bash
gunicorn -k uvicorn.workers.UvicornWorker -w 4 -b 0.0.0.0:8000 app.main:app
```

## API Documentation Access

The API provides interactive documentation:

- **Swagger UI**: [http://localhost:8000/api/docs](http://localhost:8000/api/docs)
- **ReDoc**: [http://localhost:8000/api/redoc](http://localhost:8000/api/redoc)
- **OpenAPI JSON**: [http://localhost:8000/api/openapi.json](http://localhost:8000/api/openapi.json)

## Support and Contact

For issues or questions, please contact the API maintainers or check the project repository for additional documentation and examples.