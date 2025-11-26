import discord
from discord.ext import commands
import os
import sys
from config import Config

# Set up intents
intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True
intents.guilds = True

# Create bot instance
bot = commands.Bot(
    command_prefix=commands.when_mentioned_or('!'),
    intents=intents,
    help_command=None
)

@bot.event
async def on_ready():
    """Called when the bot is ready"""
    print(f'{bot.user} has connected to Discord!')
    print(f'Bot is in {len(bot.guilds)} guilds')
    
    # Set bot status
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.listening,
            name="music commands | !help"
        )
    )

@bot.event
async def on_guild_join(guild):
    """Called when the bot joins a new guild"""
    print(f"Joined new guild: {guild.name} (ID: {guild.id})")

@bot.event
async def on_guild_remove(guild):
    """Called when the bot leaves a guild"""
    print(f"Left guild: {guild.name} (ID: {guild.id})")
    
    # Clean up guild-specific data
    if hasattr(bot, 'get_cog'):
        music_cog = bot.get_cog('Music')
        if music_cog:
            if guild.id in music_cog.audio_players:
                player = music_cog.audio_players[guild.id]
                await player.disconnect()
                del music_cog.audio_players[guild.id]
            
            if guild.id in music_cog.queue_managers:
                del music_cog.queue_managers[guild.id]

@bot.command(name='help')
async def help_command(ctx: commands.Context, command: str = None):
    """Show help for commands"""
    if command:
        # Show help for specific command
        cmd = bot.get_command(command)
        if cmd:
            embed = discord.Embed(
                title=f"Help: {cmd.name}",
                description=cmd.help or "No description available.",
                color=discord.Color.blue()
            )
            
            if cmd.aliases:
                embed.add_field(name="Aliases", value=", ".join(cmd.aliases))
            
            if cmd.signature:
                embed.add_field(name="Usage", value=f"!{cmd.name} {cmd.signature}")
            
            await ctx.send(embed=embed)
        else:
            await ctx.send(f"Command `{command}` not found.")
    else:
        # Show general help
        embed = discord.Embed(
            title="Music Bot Help",
            description="A comprehensive music bot supporting YouTube, Spotify, and SoundCloud!",
            color=discord.Color.blue()
        )
        
        # Music commands
        music_commands = [
            ("!play [query]", "Play a track from YouTube, Spotify, or SoundCloud"),
            ("!skip", "Skip the current track"),
            ("!pause", "Pause the current track"),
            ("!resume", "Resume playback"),
            ("!stop", "Stop playback and clear queue"),
            ("!queue", "Show the current queue"),
            ("!join", "Join your voice channel"),
            ("!leave", "Leave the voice channel"),
        ]
        
        # Queue management
        queue_commands = [
            ("!remove [position]", "Remove a track from queue"),
            ("!clear", "Clear the queue"),
            ("!shuffle", "Toggle shuffle mode"),
            ("!repeat [mode]", "Set repeat mode (off, track, queue)"),
            ("!export", "Export current queue as playlist"),
            ("!import", "Import playlist from JSON file"),
        ]
        
        # Audio effects
        effects_commands = [
            ("!volume [0-150]", "Set volume (0-150%)"),
            ("!bassboost [-20-20]", "Set bass boost"),
            ("!effects", "Show current effects"),
            ("!effects reset", "Reset all effects"),
            ("!effects treble [value]", "Set treble (-20 to 20)"),
            ("!effects speed [value]", "Set speed (0.5 to 2.0)"),
            ("!effects pitch [value]", "Set pitch (0.5 to 2.0)"),
        ]
        
        embed.add_field(
            name="🎵 Music Commands",
            value="\n".join([f"`{cmd}` - {desc}" for cmd, desc in music_commands]),
            inline=False
        )
        
        embed.add_field(
            name="📋 Queue Management",
            value="\n".join([f"`{cmd}` - {desc}" for cmd, desc in queue_commands]),
            inline=False
        )
        
        embed.add_field(
            name="🎛️ Audio Effects",
            value="\n".join([f"`{cmd}` - {desc}" for cmd, desc in effects_commands]),
            inline=False
        )
        
        embed.add_field(
            name="📝 Usage Examples",
            value=(
                "• `!play never gonna give you up`\n"
                "• `!play https://youtube.com/watch?v=dQw4w9WgXcQ`\n"
                "• `!play https://open.spotify.com/track/...`\n"
                "• `!volume 75`\n"
                "• `!effects speed 1.5`"
            ),
            inline=False
        )
        
        embed.set_footer(text="Use !help [command] for more info on a specific command")
        
        await ctx.send(embed=embed)

@bot.command(name='ping')
async def ping(ctx: commands.Context):
    """Check bot latency"""
    latency = round(bot.latency * 1000)
    await ctx.send(f"Pong! {latency}ms")

async def load_cogs():
    """Load all cogs"""
    try:
        await bot.load_extension('cogs.music')
        print("Loaded music cog")
    except Exception as e:
        print(f"Failed to load music cog: {e}")

def main():
    """Main function to run the bot"""
    # Check for required environment variables
    if not Config.DISCORD_TOKEN:
        print("Error: DISCORD_TOKEN environment variable is required!")
        print("Please copy .env.example to .env and fill in your bot token.")
        sys.exit(1)
    
    # Load cogs
    asyncio.run(load_cogs())
    
    # Run the bot
    try:
        bot.run(Config.DISCORD_TOKEN)
    except discord.errors.LoginFailure:
        print("Error: Invalid Discord token!")
        sys.exit(1)
    except Exception as e:
        print(f"Error running bot: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()