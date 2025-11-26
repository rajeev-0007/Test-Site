import asyncio
import json
import random
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, asdict
from datetime import datetime

@dataclass
class Track:
    title: str
    url: str
    duration: int  # in seconds
    requester: str  # Discord user ID
    source: str  # 'youtube', 'spotify', 'soundcloud'
    thumbnail: Optional[str] = None
    artist: Optional[str] = None
    album: Optional[str] = None
    added_at: datetime = None
    
    def __post_init__(self):
        if self.added_at is None:
            self.added_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert track to dictionary for serialization"""
        data = asdict(self)
        data['added_at'] = self.added_at.isoformat() if self.added_at else None
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Track':
        """Create track from dictionary"""
        if data.get('added_at'):
            data['added_at'] = datetime.fromisoformat(data['added_at'])
        return cls(**data)

class QueueManager:
    def __init__(self, guild_id: int):
        self.guild_id = guild_id
        self.queue: List[Track] = []
        self.history: List[Track] = []
        self.current_track: Optional[Track] = None
        self.repeat_mode = 'off'  # 'off', 'track', 'queue'
        self.shuffle = False
        self._lock = asyncio.Lock()
    
    async def add_track(self, track: Track) -> int:
        """Add a track to the queue and return its position"""
        async with self._lock:
            self.queue.append(track)
            return len(self.queue) - 1
    
    async def add_tracks(self, tracks: List[Track]) -> List[int]:
        """Add multiple tracks to the queue"""
        async with self._lock:
            positions = []
            for track in tracks:
                self.queue.append(track)
                positions.append(len(self.queue) - 1)
            return positions
    
    async def get_next_track(self) -> Optional[Track]:
        """Get the next track to play"""
        async with self._lock:
            if not self.queue:
                return None
            
            if self.shuffle:
                # Get a random track from the queue
                track = random.choice(self.queue)
                self.queue.remove(track)
            else:
                # Get the first track
                track = self.queue.pop(0)
            
            # Add current track to history
            if self.current_track:
                self.history.append(self.current_track)
            
            self.current_track = track
            
            # Handle repeat modes
            if self.repeat_mode == 'track':
                # Re-add the current track to the front of the queue
                self.queue.insert(0, track)
            elif self.repeat_mode == 'queue':
                # Re-add the track to the end of the queue
                self.queue.append(track)
            
            return track
    
    async def remove_track(self, position: int) -> Optional[Track]:
        """Remove a track from the queue by position"""
        async with self._lock:
            if 0 <= position < len(self.queue):
                return self.queue.pop(position)
            return None
    
    async def clear_queue(self) -> int:
        """Clear the queue and return the number of tracks removed"""
        async with self._lock:
            count = len(self.queue)
            self.queue.clear()
            return count
    
    async def get_queue(self) -> List[Track]:
        """Get a copy of the current queue"""
        async with self._lock:
            return self.queue.copy()
    
    async def get_history(self) -> List[Track]:
        """Get a copy of the play history"""
        async with self._lock:
            return self.history.copy()
    
    async def set_repeat_mode(self, mode: str) -> bool:
        """Set repeat mode: 'off', 'track', or 'queue'"""
        if mode in ['off', 'track', 'queue']:
            async with self._lock:
                self.repeat_mode = mode
            return True
        return False
    
    async def toggle_shuffle(self) -> bool:
        """Toggle shuffle mode"""
        async with self._lock:
            self.shuffle = not self.shuffle
            return self.shuffle
    
    async def move_track(self, from_pos: int, to_pos: int) -> bool:
        """Move a track from one position to another"""
        async with self._lock:
            if (0 <= from_pos < len(self.queue) and 
                0 <= to_pos < len(self.queue) and 
                from_pos != to_pos):
                track = self.queue.pop(from_pos)
                self.queue.insert(to_pos, track)
                return True
            return False
    
    async def export_playlist(self) -> Dict[str, Any]:
        """Export current queue as a playlist"""
        async with self._lock:
            return {
                'guild_id': self.guild_id,
                'tracks': [track.to_dict() for track in self.queue],
                'exported_at': datetime.now().isoformat(),
                'settings': {
                    'repeat_mode': self.repeat_mode,
                    'shuffle': self.shuffle
                }
            }
    
    async def import_playlist(self, playlist_data: Dict[str, Any]) -> int:
        """Import tracks from playlist data"""
        async with self._lock:
            tracks = []
            for track_data in playlist_data.get('tracks', []):
                track = Track.from_dict(track_data)
                tracks.append(track)
            
            self.queue.extend(tracks)
            
            # Apply settings if present
            settings = playlist_data.get('settings', {})
            if 'repeat_mode' in settings:
                self.repeat_mode = settings['repeat_mode']
            if 'shuffle' in settings:
                self.shuffle = settings['shuffle']
            
            return len(tracks)
    
    def get_queue_info(self) -> Dict[str, Any]:
        """Get information about the current queue"""
        return {
            'guild_id': self.guild_id,
            'queue_length': len(self.queue),
            'history_length': len(self.history),
            'current_track': self.current_track.to_dict() if self.current_track else None,
            'repeat_mode': self.repeat_mode,
            'shuffle': self.shuffle,
            'total_duration': sum(track.duration for track in self.queue)
        }