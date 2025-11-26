import asyncio
import discord
from typing import Optional, Dict, Any
from config import Config

class AudioEffects:
    def __init__(self):
        self.volume = Config.DEFAULT_VOLUME
        self.bass_boost = 0
        self.treble = 0
        self.speed = 1.0
        self.pitch = 1.0
    
    def set_volume(self, volume: float):
        """Set volume (0.0 to 2.0)"""
        self.volume = max(0.0, min(volume, Config.MAX_VOLUME))
    
    def set_bass_boost(self, boost: float):
        """Set bass boost (-20 to 20)"""
        self.bass_boost = max(-20, min(boost, 20))
    
    def set_treble(self, treble: float):
        """Set treble (-20 to 20)"""
        self.treble = max(-20, min(treble, 20))
    
    def set_speed(self, speed: float):
        """Set playback speed (0.5 to 2.0)"""
        self.speed = max(0.5, min(speed, 2.0))
    
    def set_pitch(self, pitch: float):
        """Set pitch (0.5 to 2.0)"""
        self.pitch = max(0.5, min(pitch, 2.0))
    
    def reset(self):
        """Reset all effects to default"""
        self.volume = Config.DEFAULT_VOLUME
        self.bass_boost = 0
        self.treble = 0
        self.speed = 1.0
        self.pitch = 1.0

class AudioPlayer:
    def __init__(self, guild_id: int):
        self.guild_id = guild_id
        self.voice_client: Optional[discord.VoiceClient] = None
        self.current_source: Optional[discord.AudioSource] = None
        self.effects = AudioEffects()
        self.is_playing = False
        self.is_paused = False
        self._lock = asyncio.Lock()
    
    async def connect(self, voice_channel: discord.VoiceChannel) -> bool:
        """Connect to a voice channel"""
        try:
            if self.voice_client and self.voice_client.is_connected():
                await self.voice_client.move_to(voice_channel)
            else:
                self.voice_client = await voice_channel.connect()
            return True
        except Exception as e:
            print(f"Error connecting to voice channel: {e}")
            return False
    
    async def disconnect(self):
        """Disconnect from voice channel"""
        if self.voice_client:
            await self.voice_client.disconnect()
            self.voice_client = None
            self.is_playing = False
            self.is_paused = False
    
    def create_audio_source(self, url: str, **kwargs) -> Optional[discord.AudioSource]:
        """Create an audio source with effects applied"""
        try:
            # Base FFmpeg options with effects
            ffmpeg_options = Config.FFMPEG_OPTIONS.copy()
            
            # Build filter string for effects
            filters = []
            
            if self.effects.volume != 1.0:
                filters.append(f"volume={self.effects.volume}")
            
            if self.effects.bass_boost != 0:
                filters.append(f"bass=g={self.effects.bass_boost}")
            
            if self.effects.treble != 0:
                filters.append(f"treble=g={self.effects.treble}")
            
            if self.effects.speed != 1.0:
                filters.append(f"atempo={self.effects.speed}")
            
            if self.effects.pitch != 1.0:
                filters.append(f"asetrate={int(Config.AUDIO_SAMPLE_RATE * self.effects.pitch)}")
                filters.append(f"aresample={Config.AUDIO_SAMPLE_RATE}")
            
            # Add filters to options
            if filters:
                filter_string = ",".join(filters)
                ffmpeg_options['options'] += f" -af \"{filter_string}\""
            
            return discord.FFmpegPCMAudio(
                url,
                **ffmpeg_options,
                **kwargs
            )
        except Exception as e:
            print(f"Error creating audio source: {e}")
            return None
    
    async def play(self, url: str):
        """Play audio from URL"""
        async with self._lock:
            if not self.voice_client:
                return False
            
            try:
                # Create audio source with current effects
                source = self.create_audio_source(url)
                if not source:
                    return False
                
                self.voice_client.play(source, after=self._after_play)
                self.current_source = source
                self.is_playing = True
                self.is_paused = False
                return True
            except Exception as e:
                print(f"Error playing audio: {e}")
                return False
    
    async def stop(self):
        """Stop playback"""
        if self.voice_client and self.voice_client.is_playing():
            self.voice_client.stop()
        self.is_playing = False
        self.is_paused = False
    
    async def pause(self):
        """Pause playback"""
        if self.voice_client and self.voice_client.is_playing() and not self.is_paused:
            self.voice_client.pause()
            self.is_paused = True
    
    async def resume(self):
        """Resume playback"""
        if self.voice_client and self.is_paused:
            self.voice_client.resume()
            self.is_paused = False
    
    def _after_play(self, error):
        """Callback after playback finishes"""
        if error:
            print(f"Playback error: {error}")
        self.is_playing = False
        self.is_paused = False