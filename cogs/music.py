import discord
from discord.ext import commands
import asyncio
from typing import Optional, List
import json
from datetime import timedelta

from utils.audio_player import AudioPlayer
from utils.queue_manager import QueueManager, Track
from utils.music_source_resolver import MusicSourceResolver
from config import Config

class Music(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.audio_players: dict[int, AudioPlayer] = {}
        self.queue_managers: dict[int, QueueManager] = {}
        self.source_resolver = MusicSourceResolver(
            Config.SPOTIFY_CLIENT_ID,
            Config.SPOTIFY_CLIENT_SECRET
        )
    
    def get_audio_player(self, guild_id: int) -> AudioPlayer:
        """Get or create audio player for guild"""
        if guild_id not in self.audio_players:
            self.audio_players[guild_id] = AudioPlayer(guild_id)
        return self.audio_players[guild_id]
    
    def get_queue_manager(self, guild_id: int) -> QueueManager:
        """Get or create queue manager for guild"""
        if guild_id not in self.queue_managers:
            self.queue_managers[guild_id] = QueueManager(guild_id)
        return self.queue_managers[guild_id]
    
    async def cog_command_error(self, ctx: commands.Context, error):
        """Handle command errors"""
        if isinstance(error, commands.CommandInvokeError):
            await ctx.send(f"An error occurred: {error.original}")
        else:
            await ctx.send(f"Error: {error}")
    
    def _format_duration(self, seconds: int) -> str:
        """Format duration in seconds to human readable string"""
        if seconds == 0:
            return "Unknown"
        
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        seconds = seconds % 60
        
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        else:
            return f"{minutes:02d}:{seconds:02d}"
    
    def _create_embed(self, title: str, description: str = "", color: discord.Color = discord.Color.blue()) -> discord.Embed:
        """Create a standardized embed"""
        embed = discord.Embed(
            title=title,
            description=description,
            color=color
        )
        embed.set_footer(text=f"Requested by {self.bot.user.name}")
        return embed
    
    @commands.command(name='join', aliases=['j'])
    async def join(self, ctx: commands.Context):
        """Join the voice channel"""
        if not ctx.author.voice:
            await ctx.send("You must be in a voice channel to use this command.")
            return
        
        voice_channel = ctx.author.voice.channel
        player = self.get_audio_player(ctx.guild.id)
        
        if await player.connect(voice_channel):
            await ctx.send(f"Joined {voice_channel.name}")
        else:
            await ctx.send("Failed to join voice channel.")
    
    @commands.command(name='leave', aliases=['disconnect', 'dc'])
    async def leave(self, ctx: commands.Context):
        """Leave the voice channel"""
        player = self.get_audio_player(ctx.guild.id)
        await player.disconnect()
        await ctx.send("Left voice channel.")
    
    @commands.command(name='play', aliases=['p'])
    async def play(self, ctx: commands.Context, *, query: str):
        """Play a track from YouTube, Spotify, or SoundCloud"""
        if not ctx.author.voice:
            await ctx.send("You must be in a voice channel to use this command.")
            return
        
        voice_channel = ctx.author.voice.channel
        player = self.get_audio_player(ctx.guild.id)
        queue_manager = self.get_queue_manager(ctx.guild.id)
        
        # Connect to voice channel if not connected
        if not player.voice_client or not player.voice_client.is_connected():
            if not await player.connect(voice_channel):
                await ctx.send("Failed to join voice channel.")
                return
        
        # Show processing message
        processing_msg = await ctx.send("🔍 Searching for tracks...")
        
        try:
            # Resolve the query
            tracks = await self.source_resolver.resolve(query, str(ctx.author.id))
            
            if not tracks:
                await processing_msg.edit(content="No tracks found.")
                return
            
            # Add tracks to queue
            if len(tracks) == 1:
                await queue_manager.add_track(tracks[0])
                track = tracks[0]
                await processing_msg.edit(
                    content=f"Added to queue: **{track.title}** ({self._format_duration(track.duration)})"
                )
            else:
                await queue_manager.add_tracks(tracks)
                await processing_msg.edit(
                    content=f"Added {len(tracks)} tracks to queue."
                )
            
            # Start playing if not already playing
            if not player.is_playing and not player.is_paused:
                await self._play_next(ctx)
        
        except Exception as e:
            await processing_msg.edit(content=f"Error: {str(e)}")
    
    async def _play_next(self, ctx: commands.Context):
        """Play the next track in queue"""
        player = self.get_audio_player(ctx.guild.id)
        queue_manager = self.get_queue_manager(ctx.guild.id)
        
        next_track = await queue_manager.get_next_track()
        if not next_track:
            return
        
        # Create embed for now playing
        embed = self._create_embed(
            "Now Playing",
            f"**{next_track.title}**\n"
            f"Duration: {self._format_duration(next_track.duration)}\n"
            f"Source: {next_track.source.title()}\n"
            f"Requested by: <@{next_track.requester}>"
        )
        
        if next_track.thumbnail:
            embed.set_thumbnail(url=next_track.thumbnail)
        
        await ctx.send(embed=embed)
        
        # Play the track
        success = await player.play(next_track.url)
        if not success:
            await ctx.send("Failed to play track.")
            # Try to play next track
            await self._play_next(ctx)
    
    @commands.command(name='skip', aliases=['next'])
    async def skip(self, ctx: commands.Context):
        """Skip the current track"""
        player = self.get_audio_player(ctx.guild.id)
        
        if player.is_playing:
            await player.stop()
            await ctx.send("Skipped current track.")
            await self._play_next(ctx)
        else:
            await ctx.send("No track is currently playing.")
    
    @commands.command(name='pause')
    async def pause(self, ctx: commands.Context):
        """Pause the current track"""
        player = self.get_audio_player(ctx.guild.id)
        
        if player.is_playing and not player.is_paused:
            await player.pause()
            await ctx.send("Paused playback.")
        else:
            await ctx.send("No track is currently playing or already paused.")
    
    @commands.command(name='resume')
    async def resume(self, ctx: commands.Context):
        """Resume the current track"""
        player = self.get_audio_player(ctx.guild.id)
        
        if player.is_paused:
            await player.resume()
            await ctx.send("Resumed playback.")
        else:
            await ctx.send("No track is currently paused.")
    
    @commands.command(name='stop')
    async def stop(self, ctx: commands.Context):
        """Stop playback and clear queue"""
        player = self.get_audio_player(ctx.guild.id)
        queue_manager = self.get_queue_manager(ctx.guild.id)
        
        await player.stop()
        await queue_manager.clear_queue()
        await ctx.send("Stopped playback and cleared queue.")
    
    @commands.command(name='queue', aliases=['q'])
    async def queue(self, ctx: commands.Context):
        """Show the current queue"""
        queue_manager = self.get_queue_manager(ctx.guild.id)
        tracks = await queue_manager.get_queue()
        
        if not tracks:
            await ctx.send("The queue is empty.")
            return
        
        embed = self._create_embed("Current Queue")
        
        # Show current track if available
        current_track = queue_manager.current_track
        if current_track:
            embed.add_field(
                name="Now Playing",
                value=f"**{current_track.title}** ({self._format_duration(current_track.duration)})",
                inline=False
            )
        
        # Show next 10 tracks in queue
        queue_text = ""
        for i, track in enumerate(tracks[:10], 1):
            queue_text += f"{i}. **{track.title}** ({self._format_duration(track.duration)}) - <@{track.requester}>\n"
        
        if len(tracks) > 10:
            queue_text += f"\n... and {len(tracks) - 10} more tracks"
        
        embed.add_field(
            name=f"Next {min(10, len(tracks))} tracks",
            value=queue_text or "No tracks in queue"
        )
        
        # Show queue info
        total_duration = sum(track.duration for track in tracks)
        embed.set_footer(
            text=f"Total tracks: {len(tracks)} | "
            f"Total duration: {self._format_duration(total_duration)} | "
            f"Repeat: {queue_manager.repeat_mode} | "
            f"Shuffle: {'On' if queue_manager.shuffle else 'Off'}"
        )
        
        await ctx.send(embed=embed)
    
    @commands.command(name='remove')
    async def remove(self, ctx: commands.Context, position: int):
        """Remove a track from the queue by position"""
        queue_manager = self.get_queue_manager(ctx.guild.id)
        
        if position < 1:
            await ctx.send("Position must be greater than 0.")
            return
        
        track = await queue_manager.remove_track(position - 1)
        if track:
            await ctx.send(f"Removed **{track.title}** from queue.")
        else:
            await ctx.send("Invalid position.")
    
    @commands.command(name='clear')
    async def clear(self, ctx: commands.Context):
        """Clear the queue"""
        queue_manager = self.get_queue_manager(ctx.guild.id)
        count = await queue_manager.clear_queue()
        await ctx.send(f"Cleared {count} tracks from queue.")
    
    @commands.command(name='shuffle')
    async def shuffle(self, ctx: commands.Context):
        """Toggle shuffle mode"""
        queue_manager = self.get_queue_manager(ctx.guild.id)
        is_shuffle = await queue_manager.toggle_shuffle()
        await ctx.send(f"Shuffle {'enabled' if is_shuffle else 'disabled'}.")
    
    @commands.command(name='repeat')
    async def repeat(self, ctx: commands.Context, mode: str = None):
        """Set repeat mode (off, track, queue)"""
        queue_manager = self.get_queue_manager(ctx.guild.id)
        
        if mode is None:
            await ctx.send(f"Current repeat mode: {queue_manager.repeat_mode}")
            return
        
        mode = mode.lower()
        if await queue_manager.set_repeat_mode(mode):
            await ctx.send(f"Repeat mode set to: {mode}")
        else:
            await ctx.send("Invalid mode. Use: off, track, or queue")
    
    @commands.command(name='volume', aliases=['vol'])
    async def volume(self, ctx: commands.Context, volume: int = None):
        """Set or show volume (0-150)"""
        player = self.get_audio_player(ctx.guild.id)
        
        if volume is None:
            current_vol = int(player.effects.volume * 100)
            await ctx.send(f"Current volume: {current_vol}%")
            return
        
        if volume < 0 or volume > 150:
            await ctx.send("Volume must be between 0 and 150.")
            return
        
        player.effects.set_volume(volume / 100)
        await ctx.send(f"Volume set to {volume}%")
    
    @commands.command(name='bassboost')
    async def bassboost(self, ctx: commands.Context, boost: int = None):
        """Set bass boost (-20 to 20)"""
        player = self.get_audio_player(ctx.guild.id)
        
        if boost is None:
            await ctx.send(f"Current bass boost: {player.effects.bass_boost}")
            return
        
        if boost < -20 or boost > 20:
            await ctx.send("Bass boost must be between -20 and 20.")
            return
        
        player.effects.set_bass_boost(boost)
        await ctx.send(f"Bass boost set to {boost}")
    
    @commands.command(name='effects')
    async def effects(self, ctx: commands.Context, command: str = None, value: float = None):
        """Control audio effects (treble, speed, pitch, reset)"""
        player = self.get_audio_player(ctx.guild.id)
        
        if command is None:
            embed = self._create_embed("Audio Effects")
            embed.add_field(name="Volume", value=f"{int(player.effects.volume * 100)}%")
            embed.add_field(name="Bass Boost", value=str(player.effects.bass_boost))
            embed.add_field(name="Treble", value=str(player.effects.treble))
            embed.add_field(name="Speed", value=f"{player.effects.speed}x")
            embed.add_field(name="Pitch", value=f"{player.effects.pitch}x")
            await ctx.send(embed=embed)
            return
        
        command = command.lower()
        
        if command == "reset":
            player.effects.reset()
            await ctx.send("All effects reset to default.")
        elif command == "treble" and value is not None:
            if -20 <= value <= 20:
                player.effects.set_treble(value)
                await ctx.send(f"Treble set to {value}")
            else:
                await ctx.send("Treble must be between -20 and 20.")
        elif command == "speed" and value is not None:
            if 0.5 <= value <= 2.0:
                player.effects.set_speed(value)
                await ctx.send(f"Speed set to {value}x")
            else:
                await ctx.send("Speed must be between 0.5 and 2.0.")
        elif command == "pitch" and value is not None:
            if 0.5 <= value <= 2.0:
                player.effects.set_pitch(value)
                await ctx.send(f"Pitch set to {value}x")
            else:
                await ctx.send("Pitch must be between 0.5 and 2.0.")
        else:
            await ctx.send("Usage: !effects [treble|speed|pitch|reset] [value]")
    
    @commands.command(name='export')
    async def export_playlist(self, ctx: commands.Context):
        """Export current queue as a playlist"""
        queue_manager = self.get_queue_manager(ctx.guild.id)
        playlist_data = await queue_manager.export_playlist()
        
        # Convert to JSON
        playlist_json = json.dumps(playlist_data, indent=2)
        
        # Send as file if too long
        if len(playlist_json) > 1900:
            file = discord.File(
                fp=playlist_json.encode(),
                filename=f"playlist_{ctx.guild.id}.json"
            )
            await ctx.send("Exported playlist:", file=file)
        else:
            await ctx.send(f"```json\n{playlist_json}\n```")
    
    @commands.command(name='import')
    async def import_playlist(self, ctx: commands.Context):
        """Import playlist from attached JSON file"""
        if not ctx.message.attachments:
            await ctx.send("Please attach a JSON playlist file.")
            return
        
        attachment = ctx.message.attachments[0]
        if not attachment.filename.endswith('.json'):
            await ctx.send("Please provide a JSON file.")
            return
        
        try:
            content = await attachment.read()
            playlist_data = json.loads(content.decode())
            
            queue_manager = self.get_queue_manager(ctx.guild.id)
            count = await queue_manager.import_playlist(playlist_data)
            
            await ctx.send(f"Imported {count} tracks from playlist.")
            
            # Start playing if nothing is playing
            player = self.get_audio_player(ctx.guild.id)
            if not player.is_playing and not player.is_paused and count > 0:
                await self._play_next(ctx)
        
        except Exception as e:
            await ctx.send(f"Error importing playlist: {str(e)}")

async def setup(bot):
    await bot.add_cog(Music(bot))