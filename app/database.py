"""
Database session management and connection setup.
"""
from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from config.settings import settings

# Create SQLAlchemy engine with connection pooling
engine = create_engine(
    settings.DATABASE_URL,
    pool_size=10,
    max_overflow=5,
    pool_timeout=30,
    pool_recycle=3600,
    echo=settings.DEBUG,
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for declarative models
Base = declarative_base()


def get_db():
    """
    Dependency function for FastAPI to provide database sessions.
    Automatically handles session lifecycle and cleanup.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def set_client_context(db, client_id: str):
    """
    Set the client_id context variable for row-level security.
    This must be called at the start of each request for RLS to work.

    Args:
        db: SQLAlchemy database session
        client_id: The client identifier to set in the session context
    """
    db.execute(
        text("SET LOCAL app.current_client_id = :client_id"),
        {"client_id": client_id}
    )


def init_db():
    """Initialize database by creating all tables."""
    Base.metadata.create_all(bind=engine)
