# FastAPI Media Application

A modular FastAPI application for media content management with authentication, content discovery, media details, search functionality, and user libraries.

## Project Structure

```
fastapi_project/
├── app/
│   ├── __init__.py
│   ├── main.py                  # Main FastAPI application
│   ├── config.py                # Configuration settings
│   ├── database.py              # Database connection setup
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   ├── v1/
│   │   │   ├── __init__.py
│   │   │   ├── auth/            # Authentication endpoints
│   │   │   │   ├── __init__.py
│   │   │   │   ├── endpoints.py
│   │   │   │   ├── models.py
│   │   │   │   ├── schemas.py
│   │   │   │   └── utils.py
│   │   │   │
│   │   │   ├── content/         # Content discovery endpoints
│   │   │   │   ├── __init__.py
│   │   │   │   ├── endpoints.py
│   │   │   │   ├── models.py
│   │   │   │   ├── schemas.py
│   │   │   │   └── utils.py
│   │   │   │
│   │   │   ├── media/           # Media details endpoints
│   │   │   │   ├── __init__.py
│   │   │   │   ├── endpoints.py
│   │   │   │   ├── models.py
│   │   │   │   ├── schemas.py
│   │   │   │   └── utils.py
│   │   │   │
│   │   │   ├── search/          # Search functionality
│   │   │   │   ├── __init__.py
│   │   │   │   ├── endpoints.py
│   │   │   │   ├── models.py
│   │   │   │   ├── schemas.py
│   │   │   │   └── utils.py
│   │   │   │
│   │   │   ├── library/         # User library endpoints
│   │   │   │   ├── __init__.py
│   │   │   │   ├── endpoints.py
│   │   │   │   ├── models.py
│   │   │   │   ├── schemas.py
│   │   │   │   └── utils.py
│   │   │   │
│   │   │   └── __init__.py
│   │   │
│   │   └── __init__.py
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── security.py           # Security utilities
│   │   ├── exceptions.py         # Custom exceptions
│   │   └── logging.py           # Logging configuration
│   │
│   ├── models/                  # Database models
│   │   ├── __init__.py
│   │   ├── base.py              # Base model
│   │   ├── user.py              # User model
│   │   ├── media.py             # Media model
│   │   ├── content.py           # Content model
│   │   ├── library.py           # Library model
│   │   └── search.py            # Search model
│   │
│   ├── schemas/                 # Pydantic schemas
│   │   ├── __init__.py
│   │   ├── user.py              # User schemas
│   │   ├── media.py             # Media schemas
│   │   ├── content.py           # Content schemas
│   │   ├── library.py           # Library schemas
│   │   └── search.py            # Search schemas
│   │
│   ├── services/                # Business logic services
│   │   ├── __init__.py
│   │   ├── auth_service.py      # Authentication service
│   │   ├── content_service.py   # Content service
│   │   ├── media_service.py     # Media service
│   │   ├── search_service.py    # Search service
│   │   └── library_service.py   # Library service
│   │
│   ├── utils/                   # Utility functions
│   │   ├── __init__.py
│   │   ├── helpers.py           # Helper functions
│   │   ├── validators.py        # Validation utilities
│   │   └── pagination.py       # Pagination utilities
│   │
│   └── tests/                   # Test files
│       ├── __init__.py
│       ├── test_auth.py
│       ├── test_content.py
│       ├── test_media.py
│       ├── test_search.py
│       └── test_library.py
│
├── requirements.txt             # Python dependencies
├── .env.example                  # Environment variables example
└── README.md                    # Project documentation
```

## Key Features

1. **Authentication and User Management**
   - User registration and login
   - JWT token-based authentication
   - Password hashing with bcrypt
   - User profile management (retrieve and update)
   - Admin user management endpoints
   - Secure password storage and verification
   - Token refresh functionality
   - Comprehensive error handling

2. **Content Discovery Endpoints**
   - Trending movies and TV shows (day/week)
   - Popular movies, top-rated movies, and upcoming movies
   - Popular TV series with region filtering (e.g., ?region=KR for KDrama)
   - Popular Anime (filtered by Genre ID 16 + original language 'ja')
   - List available genres for Movies and TV
   - TMDB API integration for comprehensive media data

3. **Media Details Endpoints**
   - Detailed media information
   - Related content
   - Media metadata
   - Content ratings and reviews

4. **Search Functionality**
   - Full-text search
   - Advanced filtering
   - Search suggestions
   - Search history

5. **User Library Endpoints**
   - User content collections
   - Favorites and bookmarks
   - Watch history
   - Personalized recommendations

## Setup Instructions

1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

**Note**: This project uses `passlib==1.7.4` and `bcrypt==4.0.1` for password hashing. These specific versions are compatible and resolve known dependency conflicts. Do not upgrade these packages separately as it may cause version incompatibility issues.

3. Set up environment variables by copying `.env.example` to `.env` and configuring appropriately.

4. Run the application:
   ```bash
   uvicorn app.main:app --reload
   ```

## API Documentation

The API documentation will be available at `/docs` (Swagger UI) and `/redoc` (ReDoc) when the application is running.

## Authentication API Endpoints

### User Registration
- **POST** `/api/v1/auth/register` - Register a new user
- **Request Body**: `{"username": "string", "email": "string", "password": "string", "full_name": "string"}`
- **Response**: User data with JWT tokens

### User Login
- **POST** `/api/v1/auth/login` - Authenticate user and get JWT tokens
- **Request Body**: `{"username": "string", "password": "string"}`
- **Response**: `{"access_token": "string", "refresh_token": "string", "token_type": "bearer"}`

### User Profile Management
- **GET** `/api/v1/auth/me` - Get current user profile (requires authentication)
- **PUT** `/api/v1/auth/me` - Update current user profile (requires authentication)

### Admin Endpoints
- **GET** `/api/v1/auth/users/{user_id}` - Get user by ID (admin only)
- **GET** `/api/v1/auth/users/username/{username}` - Get user by username (admin only)

## Security Features

- **JWT Authentication**: Secure token-based authentication with configurable expiration
- **Password Hashing**: bcrypt password hashing for secure storage
- **Input Validation**: Comprehensive validation for user data
- **Error Handling**: Custom exception handling for authentication errors
- **CORS Protection**: Configurable CORS settings for security
- **SQL Injection Protection**: Parameterized queries using SQLAlchemy
- **Rate Limiting**: Built-in FastAPI rate limiting capabilities

## Environment Variables

The application requires the following environment variables to be set:

```bash
# Database Configuration
DATABASE_URL=postgresql+asyncpg://username:password@localhost:5432/media_db
SYNC_DATABASE_URL=postgresql+psycopg2://username:password@localhost:5432/media_db

# JWT Configuration
SECRET_KEY=your-strong-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Security Configuration
CORS_ORIGINS=["http://localhost", "http://localhost:8000", "http://localhost:3000"]
CORS_METHODS=["GET", "POST", "PUT", "PATCH", "DELETE"]
CORS_HEADERS=["*"]

# TMDB Configuration (for content discovery)
TMDB_API_KEY=your-tmdb-api-key-here
TMDB_API_URL=https://api.themoviedb.org/3
```

## Running Tests

To run the authentication tests:

```bash
pytest app/tests/test_auth.py -v
```

## Usage Examples

### Register a new user
```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"username": "john_doe", "email": "john@example.com", "password": "securePassword123", "full_name": "John Doe"}'
```

### Login and get tokens
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "john_doe", "password": "securePassword123"}'
```

### Get current user profile (authenticated)
```bash
curl -X GET "http://localhost:8000/api/v1/auth/me" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Update user profile (authenticated)
```bash
curl -X PUT "http://localhost:8000/api/v1/auth/me" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"full_name": "John Doe Updated", "password": "newSecurePassword123"}'
```

## Content Discovery Usage Examples

### Get trending content
```bash
curl -X GET "http://localhost:8000/api/v1/content/discovery/trending?media_type=all&time_window=day" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Get popular movies
```bash
curl -X GET "http://localhost:8000/api/v1/content/discovery/movies/popular" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Get top rated movies
```bash
curl -X GET "http://localhost:8000/api/v1/content/discovery/movies/top-rated" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Get upcoming movies
```bash
curl -X GET "http://localhost:8000/api/v1/content/discovery/movies/upcoming" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Get popular TV shows with region filtering
```bash
curl -X GET "http://localhost:8000/api/v1/content/discovery/tv/popular?region=KR" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Get popular anime
```bash
curl -X GET "http://localhost:8000/api/v1/content/discovery/anime/popular" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Get available genres
```bash
curl -X GET "http://localhost:8000/api/v1/content/discovery/genres?media_type=movie" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```