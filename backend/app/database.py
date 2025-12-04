from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import create_engine
from app.config import settings

# Async database engine
async_engine = create_async_engine(settings.DATABASE_URL, echo=settings.DEBUG)

# Sync database engine for migrations
sync_engine = create_engine(settings.SYNC_DATABASE_URL, echo=settings.DEBUG)

# Session factory
AsyncSessionLocal = sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# Base class for models
Base = declarative_base()

def init_db():
    """Initialize database connection and create tables"""
    print("Database initialized successfully")
    # Create all tables in the database
    from sqlalchemy import inspect
    from .models.base import Base

    # Check if tables already exist
    inspector = inspect(sync_engine)
    if not inspector.has_table("users"):
        print("Creating database tables...")
        Base.metadata.create_all(bind=sync_engine)
        print("Database tables created successfully")
    else:
        print("Database tables already exist")

async def get_db():
    """Dependency to get async database session"""
    async with AsyncSessionLocal() as session:
        yield session