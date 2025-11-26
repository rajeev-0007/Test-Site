"""
Database initialization and migration script.
"""

import sys
import os
from pathlib import Path

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.database.connection import init_database, db_manager
from src.database.models import Base


def create_database():
    """Create the database and all tables."""
    print("Creating database...")
    
    # Create data directory if it doesn't exist
    os.makedirs("data", exist_ok=True)
    
    # Initialize database
    init_database()
    
    print("Database created successfully!")


def reset_database():
    """Reset the database by dropping and recreating all tables."""
    print("Resetting database...")
    
    # Drop all tables
    db_manager.drop_tables()
    print("All tables dropped.")
    
    # Recreate tables
    create_database()


def check_database():
    """Check if database exists and is accessible."""
    try:
        with db_manager.get_sync_session() as session:
            # Try to query guilds table
            from src.database.models import Guild
            guild_count = session.query(Guild).count()
            print(f"Database is accessible. Found {guild_count} guilds.")
            return True
    except Exception as e:
        print(f"Database check failed: {e}")
        return False


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python init_db.py [create|reset|check]")
        sys.exit(1)
    
    command = sys.argv[1].lower()
    
    if command == "create":
        create_database()
    elif command == "reset":
        reset_database()
    elif command == "check":
        check_database()
    else:
        print("Unknown command. Usage: python init_db.py [create|reset|check]")
        sys.exit(1)