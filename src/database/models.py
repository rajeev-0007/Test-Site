"""
SQLAlchemy models for the Discord music bot database.
"""

from datetime import datetime
from typing import List, Optional
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class Guild(Base):
    """Guild configuration and settings."""
    __tablename__ = "guilds"
    
    id = Column(Integer, primary_key=True)
    guild_id = Column(Integer, unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    prefix = Column(String(10), default="!")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    admin_roles = relationship("GuildAdminRole", back_populates="guild", cascade="all, delete-orphan")
    playlists = relationship("Playlist", back_populates="guild", cascade="all, delete-orphan")
    queue = relationship("MusicQueue", back_populates="guild", uselist=False, cascade="all, delete-orphan")


class GuildAdminRole(Base):
    """Admin roles for guild permission management."""
    __tablename__ = "guild_admin_roles"
    
    id = Column(Integer, primary_key=True)
    guild_id = Column(Integer, ForeignKey("guilds.id"), nullable=False)
    role_id = Column(Integer, nullable=False)
    role_name = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    guild = relationship("Guild", back_populates="admin_roles")


class Playlist(Base):
    """Saved playlists for guilds."""
    __tablename__ = "playlists"
    
    id = Column(Integer, primary_key=True)
    guild_id = Column(Integer, ForeignKey("guilds.id"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    created_by = Column(Integer, nullable=False)  # Discord user ID
    created_by_name = Column(String(255), nullable=False)
    is_public = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    guild = relationship("Guild", back_populates="playlists")
    songs = relationship("PlaylistSong", back_populates="playlist", cascade="all, delete-orphan")


class PlaylistSong(Base):
    """Individual songs within a playlist."""
    __tablename__ = "playlist_songs"
    
    id = Column(Integer, primary_key=True)
    playlist_id = Column(Integer, ForeignKey("playlists.id"), nullable=False)
    title = Column(String(500), nullable=False)
    url = Column(String(1000), nullable=False)
    duration = Column(Integer, nullable=True)  # Duration in seconds
    uploader = Column(String(255), nullable=True)
    thumbnail_url = Column(String(1000), nullable=True)
    position = Column(Integer, nullable=False)  # Position in playlist
    added_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    playlist = relationship("Playlist", back_populates="songs")


class MusicQueue(Base):
    """Current music queue for each guild."""
    __tablename__ = "music_queues"
    
    id = Column(Integer, primary_key=True)
    guild_id = Column(Integer, ForeignKey("guilds.id"), unique=True, nullable=False)
    current_song_title = Column(String(500), nullable=True)
    current_song_url = Column(String(1000), nullable=True)
    current_song_duration = Column(Integer, nullable=True)
    current_song_uploader = Column(String(255), nullable=True)
    current_song_thumbnail = Column(String(1000), nullable=True)
    current_song_requester = Column(Integer, nullable=True)
    current_song_requester_name = Column(String(255), nullable=True)
    is_playing = Column(Boolean, default=False)
    is_paused = Column(Boolean, default=False)
    volume = Column(Integer, default=50)  # 0-100
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    guild = relationship("Guild", back_populates="queue")
    queued_songs = relationship("QueuedSong", back_populates="queue", cascade="all, delete-orphan")


class QueuedSong(Base):
    """Individual songs in the current queue."""
    __tablename__ = "queued_songs"
    
    id = Column(Integer, primary_key=True)
    queue_id = Column(Integer, ForeignKey("music_queues.id"), nullable=False)
    title = Column(String(500), nullable=False)
    url = Column(String(1000), nullable=False)
    duration = Column(Integer, nullable=True)
    uploader = Column(String(255), nullable=True)
    thumbnail_url = Column(String(1000), nullable=True)
    requester = Column(Integer, nullable=False)
    requester_name = Column(String(255), nullable=False)
    position = Column(Integer, nullable=False)
    added_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    queue = relationship("MusicQueue", back_populates="queued_songs")