import discord
from discord.ext import commands
import os
import sys
from dotenv import load_dotenv

from ..utils.logger import setup_logger
from ..utils.error_handler import ErrorHandler
from ..database.connection import init_database


class MusicBot(commands.Bot):
    """Main Discord bot class with enhanced error handling and logging."""
    
    def __init__(self):
        # Load environment variables
        load_dotenv()
        
        # Get configuration
        token = os.getenv("DISCORD_BOT_TOKEN")
        command_prefix = os.getenv("COMMAND_PREFIX", "!")
        log_level = os.getenv("LOG_LEVEL", "INFO")
        error_channel_id = os.getenv("ERROR_CHANNEL_ID")
        
        if not token:
            raise ValueError("DISCORD_BOT_TOKEN environment variable is required")
        
        # Set up intents
        intents = discord.Intents.default()
        intents.message_content = True
        intents.guilds = True
        intents.voice_states = True
        
        # Initialize bot
        super().__init__(
            command_prefix=commands.when_mentioned_or(command_prefix),
            intents=intents,
            help_command=None,  # We'll use our own help command
            case_insensitive=True
        )
        
        # Set up logger
        self.logger = setup_logger("MusicBot", log_level, "logs/bot.log")
        
        # Set up error handler
        self.error_handler = ErrorHandler(
            self, 
            int(error_channel_id) if error_channel_id else None
        )
        
        self.logger.info("MusicBot initialized")
    
    async def setup_hook(self):
        """Set up the bot when it's ready."""
        self.logger.info("Setting up bot...")
        
        # Initialize database
        try:
            init_database()
            self.logger.info("Database initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize database: {e}")
            raise
        
        # Load cogs
        await self.load_cogs()
        
        # Call setup hooks for loaded cogs
        await self.setup_cog_hooks()
        
        # Set up event listeners
        self.setup_listeners()
        
        self.logger.info("Bot setup complete")
    
    async def load_cogs(self):
        """Load all cogs from the cogs directory."""
        cogs_dir = "src.cogs"
        
        # List of cogs to load
        cogs_to_load = [
            "src.cogs.help",
            "src.cogs.music",
            "src.cogs.playlist",
            "src.cogs.admin"
        ]
        
        for cog in cogs_to_load:
            try:
                await self.load_extension(cog)
                self.logger.info(f"Loaded cog: {cog}")
            except Exception as e:
                self.logger.error(f"Failed to load cog {cog}: {e}")
    
    async def setup_cog_hooks(self):
        """Call setup hooks for all loaded cogs."""
        for cog_name, cog in self.cogs.items():
            if hasattr(cog, 'setup_hook'):
                try:
                    await cog.setup_hook()
                    self.logger.info(f"Called setup hook for cog: {cog_name}")
                except Exception as e:
                    self.logger.error(f"Failed to call setup hook for cog {cog_name}: {e}")
    
    def setup_listeners(self):
        """Set up event listeners."""
        
        @self.event
        async def on_ready():
            """Called when the bot is ready."""
            self.logger.info(f"Bot is ready! Logged in as {self.user}")
            self.logger.info(f"Bot ID: {self.user.id}")
            self.logger.info(f"Connected to {len(self.guilds)} guilds")
            
            # Set bot status
            activity = discord.Activity(
                type=discord.ActivityType.listening,
                name=f"{self.command_prefix}help"
            )
            await self.change_presence(activity=activity)
        
        @self.event
        async def on_guild_join(guild):
            """Called when the bot joins a new guild."""
            self.logger.info(f"Joined new guild: {guild.name} (ID: {guild.id})")
        
        @self.event
        async def on_guild_remove(guild):
            """Called when the bot leaves a guild."""
            self.logger.info(f"Left guild: {guild.name} (ID: {guild.id})")
        
        @self.event
        async def on_command_error(ctx: commands.Context, error: commands.CommandError):
            """Handle command errors."""
            await self.error_handler.handle_command_error(ctx, error)
        
        @self.event
        async def on_error(event_name: str, *args, **kwargs):
            """Handle event errors."""
            _, error, _ = sys.exc_info()
            if error:
                await self.error_handler.handle_event_error(event_name, error, *args, **kwargs)
        
        self.logger.info("Event listeners set up")
    
    async def close(self):
        """Clean shutdown of the bot."""
        self.logger.info("Shutting down bot...")
        await super().close()
        self.logger.info("Bot shutdown complete")
    
    def run(self, token: str = None):
        """Run the bot with the given token."""
        if token is None:
            token = os.getenv("DISCORD_BOT_TOKEN")
        
        if not token:
            raise ValueError("Discord bot token is required")
        
        self.logger.info("Starting bot...")
        super().run(token, log_handler=None)  # We handle logging ourselves