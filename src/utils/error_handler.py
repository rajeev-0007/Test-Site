import discord
from discord.ext import commands
from typing import Optional
import traceback
import sys

from .logger import get_logger


class ErrorHandler:
    """Centralized error handler for the Discord bot."""
    
    def __init__(self, bot: commands.Bot, error_channel_id: Optional[int] = None):
        self.bot = bot
        self.error_channel_id = error_channel_id
        self.logger = get_logger("ErrorHandler")
    
    async def handle_command_error(self, ctx: commands.Context, error: commands.CommandError):
        """Handle command errors."""
        self.logger.error(f"Command error in {ctx.command.name if ctx.command else 'unknown command'}: {error}")
        
        if isinstance(error, commands.CommandNotFound):
            await ctx.send("❌ Command not found. Use `!help` to see available commands.")
            return
        
        if isinstance(error, commands.MissingRequiredArgument):
            await ctx.send(f"❌ Missing required argument: `{error.param.name}`")
            return
        
        if isinstance(error, commands.BadArgument):
            await ctx.send(f"❌ Invalid argument: {error}")
            return
        
        if isinstance(error, commands.MissingPermissions):
            await ctx.send("❌ You don't have permission to use this command.")
            return
        
        if isinstance(error, commands.BotMissingPermissions):
            await ctx.send("❌ I don't have permission to perform this action.")
            return
        
        if isinstance(error, commands.CommandOnCooldown):
            await ctx.send(f"❌ This command is on cooldown. Try again in {error.retry_after:.1f} seconds.")
            return
        
        # Handle other unexpected errors
        await self.handle_unexpected_error(ctx, error)
    
    async def handle_unexpected_error(self, ctx: commands.Context, error: Exception):
        """Handle unexpected errors."""
        error_msg = f"An unexpected error occurred: {str(error)}"
        await ctx.send(f"❌ {error_msg}")
        
        # Log full traceback
        self.logger.error(f"Unexpected error in {ctx.command.name if ctx.command else 'unknown command'}:\n{traceback.format_exc()}")
        
        # Send to error channel if configured
        if self.error_channel_id:
            try:
                error_channel = self.bot.get_channel(self.error_channel_id)
                if error_channel:
                    embed = discord.Embed(
                        title="🚨 Bot Error",
                        color=discord.Color.red()
                    )
                    embed.add_field(name="Command", value=ctx.command.name if ctx.command else "Unknown")
                    embed.add_field(name="User", value=f"{ctx.author} ({ctx.author.id})")
                    embed.add_field(name="Guild", value=f"{ctx.guild.name} ({ctx.guild.id})" if ctx.guild else "DM")
                    embed.add_field(name="Channel", value=f"{ctx.channel.name} ({ctx.channel.id})")
                    embed.add_field(name="Error", value=f"```{str(error)}```", inline=False)
                    
                    # Add traceback if it's not too long
                    tb_str = traceback.format_exc()
                    if len(tb_str) <= 1000:
                        embed.add_field(name="Traceback", value=f"```{tb_str}```", inline=False)
                    else:
                        embed.add_field(name="Traceback", value=f"```{tb_str[:1000]}...```", inline=False)
                    
                    await error_channel.send(embed=embed)
            except Exception as e:
                self.logger.error(f"Failed to send error to error channel: {e}")
    
    async def handle_event_error(self, event_name: str, error: Exception, *args, **kwargs):
        """Handle event errors."""
        self.logger.error(f"Error in event {event_name}: {error}\n{traceback.format_exc()}")
        
        # Send to error channel if configured
        if self.error_channel_id:
            try:
                error_channel = self.bot.get_channel(self.error_channel_id)
                if error_channel:
                    embed = discord.Embed(
                        title="🚨 Event Error",
                        color=discord.Color.red()
                    )
                    embed.add_field(name="Event", value=event_name)
                    embed.add_field(name="Error", value=f"```{str(error)}```", inline=False)
                    
                    # Add traceback if it's not too long
                    tb_str = traceback.format_exc()
                    if len(tb_str) <= 1000:
                        embed.add_field(name="Traceback", value=f"```{tb_str}```", inline=False)
                    else:
                        embed.add_field(name="Traceback", value=f"```{tb_str[:1000]}...```", inline=False)
                    
                    await error_channel.send(embed=embed)
            except Exception as e:
                self.logger.error(f"Failed to send event error to error channel: {e}")