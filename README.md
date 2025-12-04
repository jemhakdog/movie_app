# Movie App

A comprehensive movie discovery and streaming application with both frontend and backend components.

## Features

- Browse popular and trending movies and TV shows
- Detailed movie/TV show information
- Cast and crew information
- Similar content recommendations
- Search functionality
- User authentication and watchlist management
- Responsive design for all devices

## Tech Stack

### Backend
- Python (FastAPI)
- SQLAlchemy (Database ORM)
- Redis (Caching)
- TMDB API for movie data

### Frontend
- HTML5
- CSS (Tailwind CSS)
- JavaScript (ES6+)
- Fetch API for HTTP requests

## Installation

### Prerequisites
- Python 3.8+
- Node.js (for development tools)
- Redis server
- TMDB API key

### Backend Setup

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd movie_app
   ```

2. Navigate to the backend directory:
   ```bash
   cd backend
   ```

3. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the backend directory based on `.env.example`:
   ```env
   # Database Configuration
   DATABASE_URL=sqlite+aiosqlite:///./media_db.sqlite
   SYNC_DATABASE_URL=sqlite:///./media_db.sqlite

   # JWT Configuration
   SECRET_KEY=your-super-secret-key-here
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=30
   REFRESH_TOKEN_EXPIRE_DAYS=7

   # API Configuration
   API_V1_STR=/api/v1
   DEBUG=True

   # TMDB Configuration
   TMDB_API_KEY=your-tmdb-api-key-here
   TMDB_API_URL=https://api.themoviedb.org/3

   # Redis Configuration
   REDIS_HOST=localhost
   REDIS_PORT=6379
   REDIS_PASSWORD=
   REDIS_DB=0
   ```

5. Install Redis and start the server

6. Start the backend server:
   ```bash
   python -m uvicorn app.main:app --host 0.0.0.0 --port 8001
   ```

### Frontend Setup

1. The frontend is served as static files. You can use any web server to serve the `frontend` directory.

2. Using Python's built-in server:
   ```bash
   cd frontend
   python -m http.server 3000
   ```

3. Or using Node's http-server:
   ```bash
   cd frontend
   npx http-server -p 3000
   ```

## Configuration

### TMDB API Key
To use the application, you need to get an API key from [The Movie Database (TMDB)](https://www.themoviedb.org/settings/api).

1. Create an account on TMDB
2. Go to Settings > API
3. Request an API key
4. Add the API key to your `.env` file

### Environment Variables
All sensitive configuration values should be stored in the `.env` file in the backend directory.

## API Endpoints

The backend provides the following API endpoints:

- `/api/v1/auth` - Authentication routes (login, register)
- `/api/v1/content` - Content discovery (trending, popular)
- `/api/v1/media` - Media details (movies, TV shows)
- `/api/v1/search` - Search functionality
- `/api/v1/library` - User library (watchlist)

## Frontend Pages

- `index.html` - Home page with trending content
- `details.html` - Movie/TV show details page
- `search.html` - Search results page
- `login.html` - User login
- `register.html` - User registration
- `library.html` - User's watchlist

## Security

- JWT-based authentication
- Passwords are hashed using bcrypt
- All sensitive data is stored in environment variables
- Input validation and sanitization
- CORS configured for secure cross-origin requests

## Caching

The application uses Redis for caching to improve performance:
- Short TTL for user-specific data (5 minutes)
- Medium TTL for trending/search data (1 hour)
- Long TTL for movie/TV details (24 hours)
- Static TTL for genres (7 days)

## Development

To contribute to this project:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.