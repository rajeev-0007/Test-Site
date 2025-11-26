import discord
from discord.ext import commands
import asyncio
import yt_dlp
from typing import Optional, List

from ..utils.logger import get_logger
from ..database.connection import get_db
from ..database.dao import MusicQueueDAO, GuildDAO
from ..database.permissions import has_permission, PermissionLevel


class Music(commands.Cog):
    """Music commands for the Discord bot."""
    
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.logger = get_logger("MusicCog")
        
        # YouTube DL options
        self.ytdl_format_options = {
            'format': 'bestaudio/best',
            'outtmpl': '%(extractor)s-%(id)s-%(title)s.%(ext)s',
            'restrictfilenames': True,
            'noplaylist': True,
            'nocheckcertificate': True,
            'ignoreerrors': False,
            'logtostderr': False,
            'quiet': True,
            'no_warnings': True,
            'default_search': 'auto',
            'source_address': '0.0.0.0',
        }
        
        # FFmpeg options
        self.ffmpeg_options = {
            'options': '-vn',
            'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5'
        }
        
        self.ytdl = yt_dlp.YoutubeDL(self.ytdl_format_options)
        
        # Voice state management - keep for runtime, but persist to DB
        self.voice_clients = {}
    
    class YTDLSource(discord.PCMVolumeTransformer):
        """YouTube audio source for Discord voice client."""
        
        def __init__(self, source, *, data, volume=0.5):
            super().__init__(source, volume)
            self.data = data
            self.title = data.get('title')
            self.url = data.get('url')
            self.duration = data.get('duration')
            self.uploader = data.get('uploader')
            self.thumbnail = data.get('thumbnail')
        
        @classmethod
        async def from_url(cls, ytdl, url, *, loop=None, stream=False):
            """Create audio source from URL."""
            loop = loop or asyncio.get_event_loop()
            data = await loop.run_in_executor(
                None, 
                lambda: ytdl.extract_info(url, download=not stream)
            )
            
            if 'entries' in data:
                # Take first item from playlist
                data = data['entries'][0]
            
            filename = data['url'] if stream else ytdl.prepare_filename(data)
            return cls(discord.FFmpegPCMAudio(filename, **cls.ffmpeg_options), data=data)
    
    def get_queue(self, guild_id: int) -> List:
        """Get queue from database for a guild."""
        with next(get_db()) as db:
            return MusicQueueDAO.get_queue_songs(db, guild_id)
    
    async def join_voice_channel(self, ctx: commands.Context):
        """Join the voice channel of the command author."""
        if not ctx.author.voice:
            await ctx.send("❌ You need to be in a voice channel to use this command.")
            return False
        
        voice_channel = ctx.author.voice.channel
        
        if ctx.voice_client:
            if ctx.voice_client.channel == voice_channel:
                return True
            await ctx.voice_client.move_to(voice_channel)
        else:
            voice_client = await voice_channel.connect()
            self.voice_clients[ctx.guild.id] = voice_client
        
        return True
    
    async def play_next(self, ctx: commands.Context):
        """Play the next song in the queue."""
        with next(get_db()) as db:
            # Get next song from database
            next_song = MusicQueueDAO.get_next_song(db, ctx.guild.id)
            
            if not next_song:
                # No more songs, update database and disconnect after a delay
                MusicQueueDAO.update_current_song(db, ctx.guild.id, is_playing=False)
                await asyncio.sleep(300)  # 5 minutes
                if ctx.voice_client and not ctx.voice_client.is_playing():
                    await ctx.voice_client.disconnect()
                    if ctx.guild.id in self.voice_clients:
                        del self.voice_clients[ctx.guild.id]
                return
            
            # Create audio source
            try:
                player = await self.YTDLSource.from_url(
                    self.ytdl, 
                    next_song.url, 
                    loop=self.bot.loop, 
                    stream=True
                )
                
                # Update database with current song
                MusicQueueDAO.update_current_song(
                    db,
                    ctx.guild.id,
                    title=next_song.title,
                    url=next_song.url,
                    duration=next_song.duration,
                    uploader=next_song.uploader,
                    thumbnail_url=next_song.thumbnail_url,
                    requester=next_song.requester,
                    requester_name=next_song.requester_name,
                    is_playing=True
                )
                
                # Play the song
                ctx.voice_client.play(
                    player, 
                    after=lambda e: self.bot.loop.create_task(self.play_next(ctx))
                )
                
                # Send now playing message
                embed = discord.Embed(
                    title="🎵 Now Playing",
                    description=f"**{player.title}**",
                    color=discord.Color.green()
                )
                
                if player.duration:
                    embed.add_field(name="Duration", value=f"{int(player.duration // 60)}:{int(player.duration % 60):02d}")
                
                if player.uploader:
                    embed.add_field(name="Uploader", value=player.uploader)
                
                if player.thumbnail:
                    embed.set_thumbnail(url=player.thumbnail)
                
                embed.set_footer(text=f"Requested by {next_song.requester_name}")
                
                await ctx.send(embed=embed)
                
            except Exception as e:
                self.logger.error(f"Error playing song: {e}")
                await ctx.send(f"❌ Error playing song: {str(e)}")
                await self.play_next(ctx)  # Try next song
    
    async def setup_hook(self):
        """Set up the cog when the bot is ready."""
        self.logger.info("Setting up Music cog...")
        
        # Restore queue states for all guilds the bot is in
        for guild in self.bot.guilds:
            await self.restore_queue_state(guild)
        
        self.logger.info("Music cog setup complete")
    
    async def restore_queue_state(self, guild: discord.Guild):
        """Restore the queue state for a guild from the database."""
        try:
            with next(get_db()) as db:
                queue_info = MusicQueueDAO.get_or_create_queue(db, guild.id)
                
                # If there was a song playing when bot shut down, clear it
                # but keep the queued songs
                if queue_info.current_song_title:
                    self.logger.info(f"Clearing current song for guild {guild.name} after restart")
                    MusicQueueDAO.update_current_song(db, guild.id, is_playing=False)
                    
        except Exception as e:
            self.logger.error(f"Error restoring queue state for guild {guild.name}: {e}")
    
    @commands.command(name="play", aliases=["p"])
    @has_permission(PermissionLevel.EVERYONE)
    async def play(self, ctx: commands.Context, *, query: str):
        """Play a song from YouTube or other sources.
        
        Args:
            query: The song name or URL to play
        """
        # Join voice channel
        if not await self.join_voice_channel(ctx):
            return
        
        # Search for the song
        try:
            # Get song info
            info = await self.bot.loop.run_in_executor(
                None,
                lambda: self.ytdl.extract_info(f"ytsearch:{query}", download=False)
            )
            
            if 'entries' not in info or not info['entries']:
                await ctx.send("❌ No results found for your query.")
                return
            
            # Take first result
            song_info = info['entries'][0]
            
            # Add to database queue
            with next(get_db()) as db:
                # Ensure guild exists in database
                GuildDAO.get_or_create_guild(db, ctx.guild.id, ctx.guild.name)
                
                # Add song to queue
                queued_song = MusicQueueDAO.add_to_queue(
                    db,
                    ctx.guild.id,
                    title=song_info['title'],
                    url=song_info['webpage_url'],
                    duration=song_info.get('duration'),
                    uploader=song_info.get('uploader'),
                    thumbnail_url=song_info.get('thumbnail'),
                    requester=ctx.author.id,
                    requester_name=ctx.author.name
                )
                
                # Get current queue size
                queue_songs = MusicQueueDAO.get_queue_songs(db, ctx.guild.id)
                position = len(queue_songs)
            
            # Send confirmation
            embed = discord.Embed(
                title="🎵 Added to Queue",
                description=f"**{song_info['title']}**",
                color=discord.Color.blue()
            )
            
            if song_info.get('duration'):
                duration = int(song_info['duration'])
                embed.add_field(name="Duration", value=f"{duration // 60}:{duration % 60:02d}")
            
            embed.add_field(name="Position in Queue", value=str(position))
            embed.set_footer(text=f"Requested by {ctx.author.name}")
            
            if song_info.get('thumbnail'):
                embed.set_thumbnail(url=song_info['thumbnail'])
            
            await ctx.send(embed=embed)
            
            # Start playing if not already playing
            if not ctx.voice_client.is_playing():
                await self.play_next(ctx)
                
        except Exception as e:
            self.logger.error(f"Error in play command: {e}")
            await ctx.send(f"❌ Error playing song: {str(e)}")
    
    @commands.command(name="skip", aliases=["s"])
    @has_permission(PermissionLevel.EVERYONE)
    async def skip(self, ctx: commands.Context):
        """Skip the currently playing song."""
        if not ctx.voice_client or not ctx.voice_client.is_playing():
            await ctx.send("❌ No song is currently playing.")
            return
        
        ctx.voice_client.stop()
        await ctx.send("⏭️ Skipped current song.")
    
    @commands.command(name="stop", aliases=["disconnect", "dc"])
    @has_permission(PermissionLevel.EVERYONE)
    async def stop(self, ctx: commands.Context):
        """Stop playing and disconnect from voice channel."""
        if not ctx.voice_client:
            await ctx.send("❌ I'm not connected to a voice channel.")
            return
        
        # Clear queue in database
        with next(get_db()) as db:
            MusicQueueDAO.clear_queue(db, ctx.guild.id)
        
        # Stop playing and disconnect
        await ctx.voice_client.disconnect()
        await ctx.send("👋 Disconnected from voice channel.")
    
    @commands.command(name="queue", aliases=["q"])
    @has_permission(PermissionLevel.EVERYONE)
    async def queue(self, ctx: commands.Context):
        """Show the current music queue."""
        with next(get_db()) as db:
            queue_songs = MusicQueueDAO.get_queue_songs(db, ctx.guild.id)
            
            # Get current song info from database
            queue_info = MusicQueueDAO.get_or_create_queue(db, ctx.guild.id)
            
        if not queue_songs and not (ctx.voice_client and ctx.voice_client.is_playing()):
            await ctx.send("📋 The queue is empty and no song is currently playing.")
            return
        
        embed = discord.Embed(
            title="🎵 Music Queue",
            color=discord.Color.purple()
        )
        
        # Show currently playing song from database
        if queue_info.current_song_title:
            current_text = f"**{queue_info.current_song_title}**"
            if queue_info.current_song_requester_name:
                current_text += f" - {queue_info.current_song_requester_name}"
            embed.add_field(
                name="🎶 Now Playing",
                value=current_text,
                inline=False
            )
        elif ctx.voice_client and ctx.voice_client.is_playing():
            # Fallback to voice client info
            current_source = ctx.voice_client.source
            if hasattr(current_source, 'title'):
                embed.add_field(
                    name="🎶 Now Playing",
                    value=f"**{current_source.title}**",
                    inline=False
                )
        
        # Show queued songs
        if queue_songs:
            queue_text = ""
            for i, song in enumerate(queue_songs[:10], 1):  # Show first 10 songs
                duration_text = ""
                if song.duration:
                    duration_text = f" ({song.duration // 60}:{song.duration % 60:02d})"
                
                queue_text += f"{i}. **{song.title}**{duration_text} - {song.requester_name}\n"
            
            if len(queue_songs) > 10:
                queue_text += f"... and {len(queue_songs) - 10} more songs"
            
            embed.add_field(
                name=f"📋 Upcoming Songs ({len(queue_songs)})",
                value=queue_text,
                inline=False
            )
        
        await ctx.send(embed=embed)
    
    @commands.command(name="volume", aliases=["vol"])
    @has_permission(PermissionLevel.EVERYONE)
    async def volume(self, ctx: commands.Context, volume: int = None):
        """Adjust the volume of the bot (0-100).
        
        Args:
            volume: The volume level to set (0-100)
        """
        if not ctx.voice_client:
            await ctx.send("❌ I'm not connected to a voice channel.")
            return
        
        if volume is None:
            # Show current volume from database
            with next(get_db()) as db:
                queue_info = MusicQueueDAO.get_or_create_queue(db, ctx.guild.id)
                await ctx.send(f"🔊 Current volume: {queue_info.volume}%")
            return
        
        # Validate volume
        if volume < 0 or volume > 100:
            await ctx.send("❌ Volume must be between 0 and 100.")
            return
        
        # Set volume in database and apply to current source
        with next(get_db()) as db:
            MusicQueueDAO.update_volume(db, ctx.guild.id, volume)
        
        if ctx.voice_client.source:
            ctx.voice_client.source.volume = volume / 100
        
        await ctx.send(f"🔊 Volume set to {volume}%")
    
    @commands.command(name="pause")
    @has_permission(PermissionLevel.EVERYONE)
    async def pause(self, ctx: commands.Context):
        """Pause the currently playing song."""
        if not ctx.voice_client or not ctx.voice_client.is_playing():
            await ctx.send("❌ No song is currently playing.")
            return
        
        ctx.voice_client.pause()
        
        # Update database
        with next(get_db()) as db:
            MusicQueueDAO.update_playback_state(db, ctx.guild.id, is_playing=False, is_paused=True)
        
        await ctx.send("⏸️ Paused the song.")
    
    @commands.command(name="resume")
    @has_permission(PermissionLevel.EVERYONE)
    async def resume(self, ctx: commands.Context):
        """Resume the paused song."""
        if not ctx.voice_client or not ctx.voice_client.is_paused():
            await ctx.send("❌ No song is currently paused.")
            return
        
        ctx.voice_client.resume()
        
        # Update database
        with next(get_db()) as db:
            MusicQueueDAO.update_playback_state(db, ctx.guild.id, is_playing=True, is_paused=False)
        
        await ctx.send("▶️ Resumed the song.")
    
    @play.before_invoke
    async def ensure_voice(self, ctx: commands.Context):
        """Ensure the bot is in a voice channel before playing."""
        if ctx.voice_client is None:
            if not await self.join_voice_channel(ctx):
                raise commands.CommandError("Could not join voice channel")


async def setup(bot: commands.Bot):
    """Setup function for the music cog."""
    await bot.add_cog(Music(bot))