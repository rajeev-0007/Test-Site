#!/usr/bin/env python3
"""
Quick script to initialize the database for the music bot.
"""

import sys
import os
from pathlib import Path

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.database.connection import init_database

if __name__ == "__main__":
    print("Initializing database...")
    try:
        init_database()
        print("✅ Database initialized successfully!")
        print("📁 Database file created at: data/music_bot.db")
    except Exception as e:
        print(f"❌ Failed to initialize database: {e}")
        sys.exit(1)