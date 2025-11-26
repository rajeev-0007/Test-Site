"""
Data access objects (DAOs) for database operations.
"""

from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from .models import (
    Guild, GuildAdminRole, Playlist, PlaylistSong, 
    MusicQueue, QueuedSong
)


class GuildDAO:
    """Data access object for Guild operations."""
    
    @staticmethod
    def get_or_create_guild(db: Session, guild_id: int, guild_name: str) -> Guild:
        """Get or create a guild record.
        
        Args:
            db: Database session
            guild_id: Discord guild ID
            guild_name: Discord guild name
            
        Returns:
            Guild: Guild record
        """
        guild = db.query(Guild).filter(Guild.guild_id == guild_id).first()
        if not guild:
            guild = Guild(guild_id=guild_id, name=guild_name)
            db.add(guild)
            db.commit()
            db.refresh(guild)
        return guild
    
    @staticmethod
    def update_guild_prefix(db: Session, guild_id: int, prefix: str) -> Optional[Guild]:
        """Update guild command prefix.
        
        Args:
            db: Database session
            guild_id: Discord guild ID
            prefix: New command prefix
            
        Returns:
            Guild: Updated guild record or None if not found
        """
        guild = db.query(Guild).filter(Guild.guild_id == guild_id).first()
        if guild:
            guild.prefix = prefix
            guild.updated_at = datetime.utcnow()
            db.commit()
            db.refresh(guild)
        return guild


class GuildAdminRoleDAO:
    """Data access object for GuildAdminRole operations."""
    
    @staticmethod
    def add_admin_role(db: Session, guild_id: int, role_id: int, role_name: str) -> GuildAdminRole:
        """Add an admin role for a guild.
        
        Args:
            db: Database session
            guild_id: Discord guild ID
            role_id: Discord role ID
            role_name: Discord role name
            
        Returns:
            GuildAdminRole: Created admin role record
        """
        # Check if role already exists
        existing = db.query(GuildAdminRole).filter(
            and_(GuildAdminRole.guild_id == guild_id, GuildAdminRole.role_id == role_id)
        ).first()
        
        if existing:
            return existing
        
        guild = GuildDAO.get_or_create_guild(db, guild_id, "")
        admin_role = GuildAdminRole(
            guild_id=guild.id,
            role_id=role_id,
            role_name=role_name
        )
        db.add(admin_role)
        db.commit()
        db.refresh(admin_role)
        return admin_role
    
    @staticmethod
    def remove_admin_role(db: Session, guild_id: int, role_id: int) -> bool:
        """Remove an admin role from a guild.
        
        Args:
            db: Database session
            guild_id: Discord guild ID
            role_id: Discord role ID
            
        Returns:
            bool: True if role was removed, False if not found
        """
        guild = db.query(Guild).filter(Guild.guild_id == guild_id).first()
        if not guild:
            return False
        
        admin_role = db.query(GuildAdminRole).filter(
            and_(GuildAdminRole.guild_id == guild.id, GuildAdminRole.role_id == role_id)
        ).first()
        
        if admin_role:
            db.delete(admin_role)
            db.commit()
            return True
        return False
    
    @staticmethod
    def get_admin_roles(db: Session, guild_id: int) -> List[GuildAdminRole]:
        """Get all admin roles for a guild.
        
        Args:
            db: Database session
            guild_id: Discord guild ID
            
        Returns:
            List[GuildAdminRole]: List of admin roles
        """
        guild = db.query(Guild).filter(Guild.guild_id == guild_id).first()
        if not guild:
            return []
        
        return db.query(GuildAdminRole).filter(GuildAdminRole.guild_id == guild.id).all()
    
    @staticmethod
    def is_admin(db: Session, guild_id: int, user_roles: List[int]) -> bool:
        """Check if a user has admin privileges based on their roles.
        
        Args:
            db: Database session
            guild_id: Discord guild ID
            user_roles: List of Discord role IDs the user has
            
        Returns:
            bool: True if user has admin privileges
        """
        guild = db.query(Guild).filter(Guild.guild_id == guild_id).first()
        if not guild:
            return False
        
        admin_role_ids = [
            role.role_id for role in db.query(GuildAdminRole).filter(
                GuildAdminRole.guild_id == guild.id
            ).all()
        ]
        
        return any(role_id in admin_role_ids for role_id in user_roles)


class PlaylistDAO:
    """Data access object for Playlist operations."""
    
    @staticmethod
    def create_playlist(
        db: Session, 
        guild_id: int, 
        name: str, 
        description: str = None,
        created_by: int = None,
        created_by_name: str = None,
        is_public: bool = True
    ) -> Playlist:
        """Create a new playlist.
        
        Args:
            db: Database session
            guild_id: Discord guild ID
            name: Playlist name
            description: Playlist description
            created_by: Discord user ID of creator
            created_by_name: Discord username of creator
            is_public: Whether playlist is public
            
        Returns:
            Playlist: Created playlist
        """
        guild = GuildDAO.get_or_create_guild(db, guild_id, "")
        
        playlist = Playlist(
            guild_id=guild.id,
            name=name,
            description=description,
            created_by=created_by,
            created_by_name=created_by_name,
            is_public=is_public
        )
        db.add(playlist)
        db.commit()
        db.refresh(playlist)
        return playlist
    
    @staticmethod
    def get_playlist(db: Session, playlist_id: int) -> Optional[Playlist]:
        """Get a playlist by ID.
        
        Args:
            db: Database session
            playlist_id: Playlist ID
            
        Returns:
            Playlist: Playlist record or None if not found
        """
        return db.query(Playlist).filter(Playlist.id == playlist_id).first()
    
    @staticmethod
    def get_guild_playlists(db: Session, guild_id: int) -> List[Playlist]:
        """Get all playlists for a guild.
        
        Args:
            db: Database session
            guild_id: Discord guild ID
            
        Returns:
            List[Playlist]: List of playlists
        """
        guild = db.query(Guild).filter(Guild.guild_id == guild_id).first()
        if not guild:
            return []
        
        return db.query(Playlist).filter(Playlist.guild_id == guild.id).all()
    
    @staticmethod
    def delete_playlist(db: Session, playlist_id: int) -> bool:
        """Delete a playlist.
        
        Args:
            db: Database session
            playlist_id: Playlist ID
            
        Returns:
            bool: True if playlist was deleted, False if not found
        """
        playlist = db.query(Playlist).filter(Playlist.id == playlist_id).first()
        if playlist:
            db.delete(playlist)
            db.commit()
            return True
        return False
    
    @staticmethod
    def add_song_to_playlist(
        db: Session,
        playlist_id: int,
        title: str,
        url: str,
        duration: int = None,
        uploader: str = None,
        thumbnail_url: str = None
    ) -> PlaylistSong:
        """Add a song to a playlist.
        
        Args:
            db: Database session
            playlist_id: Playlist ID
            title: Song title
            url: Song URL
            duration: Song duration in seconds
            uploader: Song uploader
            thumbnail_url: Song thumbnail URL
            
        Returns:
            PlaylistSong: Created playlist song record
        """
        # Get next position
        max_position = db.query(PlaylistSong).filter(
            PlaylistSong.playlist_id == playlist_id
        ).count()
        
        song = PlaylistSong(
            playlist_id=playlist_id,
            title=title,
            url=url,
            duration=duration,
            uploader=uploader,
            thumbnail_url=thumbnail_url,
            position=max_position
        )
        db.add(song)
        db.commit()
        db.refresh(song)
        return song


class MusicQueueDAO:
    """Data access object for MusicQueue operations."""
    
    @staticmethod
    def get_or_create_queue(db: Session, guild_id: int) -> MusicQueue:
        """Get or create a music queue for a guild.
        
        Args:
            db: Database session
            guild_id: Discord guild ID
            
        Returns:
            MusicQueue: Music queue record
        """
        guild = GuildDAO.get_or_create_guild(db, guild_id, "")
        
        queue = db.query(MusicQueue).filter(MusicQueue.guild_id == guild.id).first()
        if not queue:
            queue = MusicQueue(guild_id=guild.id)
            db.add(queue)
            db.commit()
            db.refresh(queue)
        return queue
    
    @staticmethod
    def update_current_song(
        db: Session,
        guild_id: int,
        title: str = None,
        url: str = None,
        duration: int = None,
        uploader: str = None,
        thumbnail_url: str = None,
        requester: int = None,
        requester_name: str = None,
        is_playing: bool = False
    ):
        """Update the currently playing song.
        
        Args:
            db: Database session
            guild_id: Discord guild ID
            title: Song title
            url: Song URL
            duration: Song duration
            uploader: Song uploader
            thumbnail_url: Song thumbnail URL
            requester: Discord user ID of requester
            requester_name: Discord username of requester
            is_playing: Whether song is currently playing
        """
        queue = MusicQueueDAO.get_or_create_queue(db, guild_id)
        
        queue.current_song_title = title
        queue.current_song_url = url
        queue.current_song_duration = duration
        queue.current_song_uploader = uploader
        queue.current_song_thumbnail = thumbnail_url
        queue.current_song_requester = requester
        queue.current_song_requester_name = requester_name
        queue.is_playing = is_playing
        queue.is_paused = False
        queue.updated_at = datetime.utcnow()
        
        db.commit()
    
    @staticmethod
    def add_to_queue(
        db: Session,
        guild_id: int,
        title: str,
        url: str,
        duration: int = None,
        uploader: str = None,
        thumbnail_url: str = None,
        requester: int = None,
        requester_name: str = None
    ) -> QueuedSong:
        """Add a song to the queue.
        
        Args:
            db: Database session
            guild_id: Discord guild ID
            title: Song title
            url: Song URL
            duration: Song duration
            uploader: Song uploader
            thumbnail_url: Song thumbnail URL
            requester: Discord user ID of requester
            requester_name: Discord username of requester
            
        Returns:
            QueuedSong: Created queued song record
        """
        queue = MusicQueueDAO.get_or_create_queue(db, guild_id)
        
        # Get next position
        max_position = db.query(QueuedSong).filter(
            QueuedSong.queue_id == queue.id
        ).count()
        
        song = QueuedSong(
            queue_id=queue.id,
            title=title,
            url=url,
            duration=duration,
            uploader=uploader,
            thumbnail_url=thumbnail_url,
            requester=requester,
            requester_name=requester_name,
            position=max_position
        )
        db.add(song)
        db.commit()
        db.refresh(song)
        return song
    
    @staticmethod
    def get_queue_songs(db: Session, guild_id: int) -> List[QueuedSong]:
        """Get all songs in the queue for a guild.
        
        Args:
            db: Database session
            guild_id: Discord guild ID
            
        Returns:
            List[QueuedSong]: List of queued songs
        """
        queue = MusicQueueDAO.get_or_create_queue(db, guild_id)
        
        return db.query(QueuedSong).filter(
            QueuedSong.queue_id == queue.id
        ).order_by(QueuedSong.position).all()
    
    @staticmethod
    def clear_queue(db: Session, guild_id: int):
        """Clear all songs from the queue.
        
        Args:
            db: Database session
            guild_id: Discord guild ID
        """
        queue = MusicQueueDAO.get_or_create_queue(db, guild_id)
        
        db.query(QueuedSong).filter(QueuedSong.queue_id == queue.id).delete()
        
        # Reset current song
        queue.current_song_title = None
        queue.current_song_url = None
        queue.current_song_duration = None
        queue.current_song_uploader = None
        queue.current_song_thumbnail = None
        queue.current_song_requester = None
        queue.current_song_requester_name = None
        queue.is_playing = False
        queue.is_paused = False
        queue.updated_at = datetime.utcnow()
        
        db.commit()
    
    @staticmethod
    def get_next_song(db: Session, guild_id: int) -> Optional[QueuedSong]:
        """Get and remove the next song from the queue.
        
        Args:
            db: Database session
            guild_id: Discord guild ID
            
        Returns:
            QueuedSong: Next song or None if queue is empty
        """
        queue = MusicQueueDAO.get_or_create_queue(db, guild_id)
        
        next_song = db.query(QueuedSong).filter(
            QueuedSong.queue_id == queue.id
        ).order_by(QueuedSong.position).first()
        
        if next_song:
            db.delete(next_song)
            
            # Update positions of remaining songs
            remaining_songs = db.query(QueuedSong).filter(
                QueuedSong.queue_id == queue.id
            ).order_by(QueuedSong.position).all()
            
            for i, song in enumerate(remaining_songs):
                song.position = i
            
            db.commit()
            db.refresh(next_song)
        
        return next_song
    
    @staticmethod
    def update_volume(db: Session, guild_id: int, volume: int):
        """Update the volume for a guild's queue.
        
        Args:
            db: Database session
            guild_id: Discord guild ID
            volume: Volume level (0-100)
        """
        queue = MusicQueueDAO.get_or_create_queue(db, guild_id)
        queue.volume = max(0, min(100, volume))
        queue.updated_at = datetime.utcnow()
        db.commit()
    
    @staticmethod
    def update_playback_state(db: Session, guild_id: int, is_playing: bool = None, is_paused: bool = None):
        """Update the playback state.
        
        Args:
            db: Database session
            guild_id: Discord guild ID
            is_playing: Whether song is playing
            is_paused: Whether song is paused
        """
        queue = MusicQueueDAO.get_or_create_queue(db, guild_id)
        
        if is_playing is not None:
            queue.is_playing = is_playing
        if is_paused is not None:
            queue.is_paused = is_paused
        
        queue.updated_at = datetime.utcnow()
        db.commit()