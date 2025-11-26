"""
Database connection and session management.
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from typing import Generator

from .models import Base


class DatabaseManager:
    """Manages database connections and sessions."""
    
    def __init__(self, database_url: str = None):
        """Initialize the database manager.
        
        Args:
            database_url: Database connection URL. Defaults to SQLite in data directory.
        """
        if database_url is None:
            # Create data directory if it doesn't exist
            os.makedirs("data", exist_ok=True)
            database_url = "sqlite:///data/music_bot.db"
        
        self.database_url = database_url
        
        # Create engine with appropriate settings for SQLite
        if database_url.startswith("sqlite"):
            self.engine = create_engine(
                database_url,
                poolclass=StaticPool,
                connect_args={
                    "check_same_thread": False,
                    "timeout": 20
                },
                echo=False  # Set to True for SQL logging
            )
        else:
            self.engine = create_engine(database_url, echo=False)
        
        # Create session factory
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def create_tables(self):
        """Create all database tables."""
        Base.metadata.create_all(bind=self.engine)
    
    def drop_tables(self):
        """Drop all database tables."""
        Base.metadata.drop_all(bind=self.engine)
    
    def get_session(self) -> Generator[Session, None, None]:
        """Get a database session.
        
        Yields:
            Session: SQLAlchemy session
        """
        session = self.SessionLocal()
        try:
            yield session
        finally:
            session.close()
    
    def get_sync_session(self) -> Session:
        """Get a synchronous database session.
        
        Returns:
            Session: SQLAlchemy session
        """
        return self.SessionLocal()


# Global database manager instance
db_manager = DatabaseManager()


def get_db() -> Generator[Session, None, None]:
    """Dependency to get database session.
    
    Yields:
        Session: Database session
    """
    yield from db_manager.get_session()


def init_database():
    """Initialize the database by creating all tables."""
    db_manager.create_tables()