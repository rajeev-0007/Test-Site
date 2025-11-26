import yt_dlp
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
import re
from typing import List, Dict, Optional, Any
from urllib.parse import urlparse
import asyncio
from utils.queue_manager import Track

class MusicSourceResolver:
    def __init__(self, spotify_client_id: str, spotify_client_secret: str):
        self.youtube_opts = {
            'format': 'bestaudio/best',
            'quiet': True,
            'no_warnings': True,
            'extractaudio': True,
            'audioformat': 'mp3',
        }
        
        # Initialize Spotify client
        if spotify_client_id and spotify_client_secret:
            client_credentials_manager = SpotifyClientCredentials(
                client_id=spotify_client_id,
                client_secret=spotify_client_secret
            )
            self.spotify = spotipy.Spotify(client_credentials_manager=client_credentials_manager)
        else:
            self.spotify = None
    
    def detect_source(self, url: str) -> str:
        """Detect the music source from URL"""
        parsed = urlparse(url.lower())
        domain = parsed.netloc
        
        if 'youtube.com' in domain or 'youtu.be' in domain:
            return 'youtube'
        elif 'spotify.com' in domain:
            return 'spotify'
        elif 'soundcloud.com' in domain:
            return 'soundcloud'
        else:
            # Try to detect by search query
            if 'spotify:track:' in url:
                return 'spotify'
            return 'youtube'  # Default to YouTube for search queries
    
    async def resolve_youtube(self, query_or_url: str, requester: str) -> List[Track]:
        """Resolve YouTube URL or search query to tracks"""
        try:
            # Check if it's a URL or search query
            if not (query_or_url.startswith('http') or query_or_url.startswith('www')):
                # It's a search query
                query_or_url = f"ytsearch:{query_or_url}"
            
            with yt_dlp.YoutubeDL(self.youtube_opts) as ydl:
                info = ydl.extract_info(query_or_url, download=False)
                
                tracks = []
                
                if info.get('_type') == 'playlist':
                    # Handle playlist
                    entries = info.get('entries', [])
                    for entry in entries:
                        if entry:
                            track = self._create_youtube_track(entry, requester)
                            if track:
                                tracks.append(track)
                else:
                    # Handle single video
                    track = self._create_youtube_track(info, requester)
                    if track:
                        tracks.append(track)
                
                return tracks
        except Exception as e:
            print(f"Error resolving YouTube: {e}")
            return []
    
    def _create_youtube_track(self, info: Dict[str, Any], requester: str) -> Optional[Track]:
        """Create a Track object from YouTube info"""
        try:
            duration = info.get('duration', 0)
            if duration is None:
                duration = 0
            
            return Track(
                title=info.get('title', 'Unknown Title'),
                url=f"https://www.youtube.com/watch?v={info.get('id', '')}",
                duration=duration,
                requester=requester,
                source='youtube',
                thumbnail=info.get('thumbnail'),
                artist=info.get('uploader'),
                album=None
            )
        except Exception as e:
            print(f"Error creating YouTube track: {e}")
            return None
    
    async def resolve_spotify(self, url_or_uri: str, requester: str) -> List[Track]:
        """Resolve Spotify URL/URI to tracks (converted to YouTube)"""
        if not self.spotify:
            print("Spotify client not initialized")
            return []
        
        try:
            # Extract Spotify ID and type
            track_id = self._extract_spotify_id(url_or_uri)
            if not track_id:
                return []
            
            # Get track info from Spotify
            track_info = self.spotify.track(track_id)
            
            # Create search query for YouTube
            artists = ', '.join([artist['name'] for artist in track_info['artists']])
            search_query = f"{track_info['name']} {artists}"
            
            # Search on YouTube
            youtube_tracks = await self.resolve_youtube(search_query, requester)
            
            # Update track info with Spotify metadata
            if youtube_tracks:
                for track in youtube_tracks:
                    track.artist = artists
                    track.album = track_info.get('album', {}).get('name')
                
            return youtube_tracks
        except Exception as e:
            print(f"Error resolving Spotify: {e}")
            return []
    
    def _extract_spotify_id(self, url_or_uri: str) -> Optional[str]:
        """Extract Spotify track ID from URL or URI"""
        patterns = [
            r'spotify\.com/track/([a-zA-Z0-9]+)',
            r'spotify:track:([a-zA-Z0-9]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url_or_uri)
            if match:
                return match.group(1)
        
        return None
    
    async def resolve_soundcloud(self, url: str, requester: str) -> List[Track]:
        """Resolve SoundCloud URL to tracks"""
        try:
            with yt_dlp.YoutubeDL(self.youtube_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                tracks = []
                
                if info.get('_type') == 'playlist':
                    # Handle playlist
                    entries = info.get('entries', [])
                    for entry in entries:
                        if entry:
                            track = self._create_soundcloud_track(entry, requester)
                            if track:
                                tracks.append(track)
                else:
                    # Handle single track
                    track = self._create_soundcloud_track(info, requester)
                    if track:
                        tracks.append(track)
                
                return tracks
        except Exception as e:
            print(f"Error resolving SoundCloud: {e}")
            return []
    
    def _create_soundcloud_track(self, info: Dict[str, Any], requester: str) -> Optional[Track]:
        """Create a Track object from SoundCloud info"""
        try:
            duration = info.get('duration', 0)
            if duration is None:
                duration = 0
            else:
                # Convert from milliseconds to seconds
                duration = duration // 1000
            
            return Track(
                title=info.get('title', 'Unknown Title'),
                url=info.get('webpage_url', info.get('url', '')),
                duration=duration,
                requester=requester,
                source='soundcloud',
                thumbnail=info.get('thumbnail'),
                artist=info.get('uploader'),
                album=None
            )
        except Exception as e:
            print(f"Error creating SoundCloud track: {e}")
            return None
    
    async def resolve(self, query_or_url: str, requester: str) -> List[Track]:
        """Main method to resolve any music source"""
        source = self.detect_source(query_or_url)
        
        if source == 'youtube':
            return await self.resolve_youtube(query_or_url, requester)
        elif source == 'spotify':
            return await self.resolve_spotify(query_or_url, requester)
        elif source == 'soundcloud':
            return await self.resolve_soundcloud(query_or_url, requester)
        else:
            # Default to YouTube search
            return await self.resolve_youtube(query_or_url, requester)