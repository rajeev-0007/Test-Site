"""
Playlist management commands for the Discord music bot.
"""

import discord
from discord.ext import commands
from typing import Optional, List

from ..utils.logger import get_logger
from ..database.connection import get_db
from ..database.dao import PlaylistDAO, GuildDAO, MusicQueueDAO
from ..database.permissions import has_permission, PermissionLevel
from ..database.models import Guild


class Playlist(commands.Cog):
    """Playlist management commands for the Discord bot."""
    
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.logger = get_logger("PlaylistCog")
    
    @commands.group(name="playlist", aliases=["pl"], invoke_without_command=True)
    @has_permission(PermissionLevel.EVERYONE)
    async def playlist(self, ctx: commands.Context):
        """Show available playlists or manage playlists.
        
        Usage: !playlist [subcommand]
        """
        with next(get_db()) as db:
            playlists = PlaylistDAO.get_guild_playlists(db, ctx.guild.id)
        
        if not playlists:
            await ctx.send("📋 No playlists found. Use `!playlist create <name>` to create one.")
            return
        
        embed = discord.Embed(
            title="🎵 Available Playlists",
            color=discord.Color.blue()
        )
        
        for playlist in playlists[:10]:  # Show first 10 playlists
            description = playlist.description or "No description"
            visibility = "🔒 Private" if not playlist.is_public else "🌐 Public"
            
            embed.add_field(
                name=f"**{playlist.name}** {visibility}",
                value=f"{description}\nCreated by {playlist.created_by_name}\nID: {playlist.id}",
                inline=False
            )
        
        if len(playlists) > 10:
            embed.set_footer(text=f"... and {len(playlists) - 10} more playlists")
        
        await ctx.send(embed=embed)
    
    @playlist.command(name="create")
    @has_permission(PermissionLevel.ADMIN)
    async def create_playlist(
        self, 
        ctx: commands.Context, 
        name: str, 
        *, 
        description: str = "No description"
    ):
        """Create a new playlist.
        
        Args:
            name: Playlist name
            description: Playlist description
        """
        try:
            with next(get_db()) as db:
                # Ensure guild exists
                GuildDAO.get_or_create_guild(db, ctx.guild.id, ctx.guild.name)
                
                playlist = PlaylistDAO.create_playlist(
                    db,
                    guild_id=ctx.guild.id,
                    name=name,
                    description=description,
                    created_by=ctx.author.id,
                    created_by_name=ctx.author.name,
                    is_public=True
                )
            
            embed = discord.Embed(
                title="✅ Playlist Created",
                description=f"**{name}** has been created successfully!",
                color=discord.Color.green()
            )
            embed.add_field(name="Description", value=description)
            embed.add_field(name="Playlist ID", value=str(playlist.id))
            embed.set_footer(text=f"Created by {ctx.author.name}")
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            self.logger.error(f"Error creating playlist: {e}")
            await ctx.send("❌ Failed to create playlist. The name might already be taken.")
    
    @playlist.command(name="delete")
    @has_permission(PermissionLevel.ADMIN)
    async def delete_playlist(self, ctx: commands.Context, playlist_id: int):
        """Delete a playlist.
        
        Args:
            playlist_id: ID of the playlist to delete
        """
        try:
            with next(get_db()) as db:
                playlist = PlaylistDAO.get_playlist(db, playlist_id)
                
                if not playlist:
                    await ctx.send("❌ Playlist not found.")
                    return
                
                # Check if playlist belongs to this guild
                guild = db.query(Guild).filter(Guild.id == playlist.guild_id).first()
                if not guild or guild.guild_id != ctx.guild.id:
                    await ctx.send("❌ You can only delete playlists from this server.")
                    return
                
                success = PlaylistDAO.delete_playlist(db, playlist_id)
                
                if success:
                    await ctx.send(f"✅ Playlist **{playlist.name}** has been deleted.")
                else:
                    await ctx.send("❌ Failed to delete playlist.")
                    
        except Exception as e:
            self.logger.error(f"Error deleting playlist: {e}")
            await ctx.send("❌ Failed to delete playlist.")
    
    @playlist.command(name="add")
    @has_permission(PermissionLevel.ADMIN)
    async def add_to_playlist(
        self, 
        ctx: commands.Context, 
        playlist_id: int, 
        *, 
        query: str
    ):
        """Add a song to a playlist.
        
        Args:
            playlist_id: ID of the playlist
            query: Song name or URL to add
        """
        try:
            # Import here to avoid circular imports
            from ..cogs.music import Music
            
            # Get the music cog to use its YouTube search functionality
            music_cog = self.bot.get_cog("Music")
            if not music_cog:
                await ctx.send("❌ Music cog not found.")
                return
            
            # Search for the song
            info = await self.bot.loop.run_in_executor(
                None,
                lambda: music_cog.ytdl.extract_info(f"ytsearch:{query}", download=False)
            )
            
            if 'entries' not in info or not info['entries']:
                await ctx.send("❌ No results found for your query.")
                return
            
            # Take first result
            song_info = info['entries'][0]
            
            with next(get_db()) as db:
                playlist = PlaylistDAO.get_playlist(db, playlist_id)
                
                if not playlist:
                    await ctx.send("❌ Playlist not found.")
                    return
                
                # Check if playlist belongs to this guild
                guild = db.query(Guild).filter(Guild.id == playlist.guild_id).first()
                if not guild or guild.guild_id != ctx.guild.id:
                    await ctx.send("❌ You can only add songs to playlists from this server.")
                    return
                
                # Add song to playlist
                PlaylistDAO.add_song_to_playlist(
                    db,
                    playlist_id=playlist_id,
                    title=song_info['title'],
                    url=song_info['webpage_url'],
                    duration=song_info.get('duration'),
                    uploader=song_info.get('uploader'),
                    thumbnail_url=song_info.get('thumbnail')
                )
            
            embed = discord.Embed(
                title="✅ Song Added to Playlist",
                description=f"**{song_info['title']}** has been added to **{playlist.name}**",
                color=discord.Color.green()
            )
            
            if song_info.get('duration'):
                duration = int(song_info['duration'])
                embed.add_field(name="Duration", value=f"{duration // 60}:{duration % 60:02d}")
            
            if song_info.get('thumbnail'):
                embed.set_thumbnail(url=song_info['thumbnail'])
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            self.logger.error(f"Error adding song to playlist: {e}")
            await ctx.send("❌ Failed to add song to playlist.")
    
    @playlist.command(name="load")
    @has_permission(PermissionLevel.EVERYONE)
    async def load_playlist(self, ctx: commands.Context, playlist_id: int):
        """Load a playlist into the current queue.
        
        Args:
            playlist_id: ID of the playlist to load
        """
        try:
            with next(get_db()) as db:
                playlist = PlaylistDAO.get_playlist(db, playlist_id)
                
                if not playlist:
                    await ctx.send("❌ Playlist not found.")
                    return
                
                # Check if playlist belongs to this guild and is public
                guild = db.query(Guild).filter(Guild.id == playlist.guild_id).first()
                if not guild or guild.guild_id != ctx.guild.id:
                    await ctx.send("❌ You can only load playlists from this server.")
                    return
                
                if not playlist.is_public:
                    # Check if user is the creator or admin
                    if playlist.created_by != ctx.author.id:
                        # Import permission check
                        from ..database.permissions import PermissionManager
                        if not PermissionManager.is_bot_admin(ctx):
                            await ctx.send("❌ This playlist is private.")
                            return
                
                # Get songs from playlist
                songs = db.query(PlaylistSong).filter(
                    PlaylistSong.playlist_id == playlist_id
                ).order_by(PlaylistSong.position).all()
                
                if not songs:
                    await ctx.send("❌ This playlist is empty.")
                    return
                
                # Add all songs to the queue
                for song in songs:
                    MusicQueueDAO.add_to_queue(
                        db,
                        ctx.guild.id,
                        title=song.title,
                        url=song.url,
                        duration=song.duration,
                        uploader=song.uploader,
                        thumbnail_url=song.thumbnail_url,
                        requester=ctx.author.id,
                        requester_name=ctx.author.name
                    )
            
            embed = discord.Embed(
                title="🎵 Playlist Loaded",
                description=f"**{playlist.name}** has been loaded into the queue with {len(songs)} songs.",
                color=discord.Color.green()
            )
            embed.set_footer(text=f"Requested by {ctx.author.name}")
            
            await ctx.send(embed=embed)
            
            # Start playing if not already playing and bot is in voice channel
            music_cog = self.bot.get_cog("Music")
            if music_cog and ctx.voice_client and not ctx.voice_client.is_playing():
                await music_cog.play_next(ctx)
            
        except Exception as e:
            self.logger.error(f"Error loading playlist: {e}")
            await ctx.send("❌ Failed to load playlist.")
    
    @playlist.command(name="show")
    @has_permission(PermissionLevel.EVERYONE)
    async def show_playlist(self, ctx: commands.Context, playlist_id: int):
        """Show the contents of a playlist.
        
        Args:
            playlist_id: ID of the playlist to show
        """
        try:
            with next(get_db()) as db:
                playlist = PlaylistDAO.get_playlist(db, playlist_id)
                
                if not playlist:
                    await ctx.send("❌ Playlist not found.")
                    return
                
                # Check if playlist belongs to this guild and is public
                guild = db.query(Guild).filter(Guild.id == playlist.guild_id).first()
                if not guild or guild.guild_id != ctx.guild.id:
                    await ctx.send("❌ You can only view playlists from this server.")
                    return
                
                if not playlist.is_public:
                    # Check if user is the creator or admin
                    if playlist.created_by != ctx.author.id:
                        from ..database.permissions import PermissionManager
                        if not PermissionManager.is_bot_admin(ctx):
                            await ctx.send("❌ This playlist is private.")
                            return
                
                # Get songs from playlist
                songs = db.query(PlaylistSong).filter(
                    PlaylistSong.playlist_id == playlist_id
                ).order_by(PlaylistSong.position).all()
            
            embed = discord.Embed(
                title=f"🎵 Playlist: {playlist.name}",
                description=playlist.description or "No description",
                color=discord.Color.blue()
            )
            
            embed.add_field(name="Created by", value=playlist.created_by_name)
            embed.add_field(name="Total Songs", value=str(len(songs)))
            
            if songs:
                songs_text = ""
                for i, song in enumerate(songs[:15], 1):  # Show first 15 songs
                    duration_text = ""
                    if song.duration:
                        duration_text = f" ({song.duration // 60}:{song.duration % 60:02d})"
                    
                    songs_text += f"{i}. **{song.title}**{duration_text}\n"
                
                if len(songs) > 15:
                    songs_text += f"... and {len(songs) - 15} more songs"
                
                embed.add_field(
                    name="Songs",
                    value=songs_text,
                    inline=False
                )
            else:
                embed.add_field(name="Songs", value="This playlist is empty.", inline=False)
            
            embed.set_footer(text=f"Playlist ID: {playlist.id}")
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            self.logger.error(f"Error showing playlist: {e}")
            await ctx.send("❌ Failed to show playlist.")


async def setup(bot: commands.Bot):
    """Setup function for the playlist cog."""
    await bot.add_cog(Playlist(bot))