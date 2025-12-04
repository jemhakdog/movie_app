import sys
import os
from pathlib import Path

# Add the project root to Python path so 'app' module can be found
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from fastapi import FastAPI
from app.config import settings
from app.database import init_db
from app.core import security, exceptions, logging
from app.api.v1 import auth, content, media, search, library
from app.services.cache_service import cache_service

def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="Media API",
        description="A comprehensive API for media content management",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json"
    )

    # Initialize database
    init_db()

    # Configure logging
    logging.configure_logging()

    # Initialize cache service
    app.state.cache_service = cache_service

    # Include API routers
    app.include_router(auth.router, prefix=settings.API_V1_STR + "/auth", tags=["auth"])
    app.include_router(content.router, prefix=settings.API_V1_STR + "/content", tags=["content"])
    app.include_router(media.router, prefix=settings.API_V1_STR + "/media", tags=["media"])
    app.include_router(search.router, prefix=settings.API_V1_STR + "/search", tags=["search"])
    app.include_router(library.router, prefix=settings.API_V1_STR + "/library", tags=["library"])

    # Add exception handlers
    exceptions.setup_exception_handlers(app)

    # Add security middleware
    security.setup_security(app)

    return app

app = create_app()

if __name__ == "__main__":
    import uvicorn
    # "app.main:app",
    uvicorn.run( app, host="0.0.0.0", port=8001)