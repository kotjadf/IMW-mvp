"""
Database initialization and session management.

Sets up SQLAlchemy connection, creates tables, and provides session factory.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from contextlib import contextmanager

from config import DATABASE_URL
from models import Base


# Create database engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # SQLite specific
    echo=False,  # Set to True for SQL query logging
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """
    Initialize database by creating all tables defined in models.
    
    This should be called once at application startup.
    """
    Base.metadata.create_all(bind=engine)
    _ensure_schema_updates()
    print("✓ Database tables created successfully")


def _ensure_schema_updates():
    """Apply lightweight schema updates for existing SQLite installations."""
    with engine.connect() as conn:
        table_info = conn.exec_driver_sql("PRAGMA table_info(user_profiles)").fetchall()
        existing_columns = {row[1] for row in table_info}

        if "profile_preferences" not in existing_columns:
            conn.exec_driver_sql("ALTER TABLE user_profiles ADD COLUMN profile_preferences JSON")
            conn.commit()


def get_db() -> Session:
    """
    Dependency injection function for FastAPI to provide database session.
    
    Usage in FastAPI endpoint:
        @app.get("/some-path")
        def some_endpoint(db: Session = Depends(get_db)):
            # Use db here
    
    Returns:
        SQLAlchemy Session object
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def get_db_context():
    """
    Context manager for database session (non-async usage).
    
    Usage:
        with get_db_context() as db:
            # Use db here
    
    Yields:
        SQLAlchemy Session object
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def reset_db():
    """
    Reset database by dropping all tables and recreating them.
    
    WARNING: This will delete all data. Use only for development/testing.
    """
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    print("✓ Database reset completed")
