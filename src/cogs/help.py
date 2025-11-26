import discord
from discord.ext import commands
from typing import Optional

from ..utils.logger import get_logger


class Help(commands.Cog):
    """Help command cog for the Discord bot."""
    
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.logger = get_logger("HelpCog")
    
    @commands.command(name="help", aliases=["h", "commands"])
    async def help_command(self, ctx: commands.Context, command_name: Optional[str] = None):
        """Show help for commands.
        
        Args:
            command_name: Optional specific command to get help for
        """
        if command_name:
            # Show help for specific command
            command = self.bot.get_command(command_name)
            if not command:
                await ctx.send(f"❌ Command `{command_name}` not found.")
                return
            
            embed = discord.Embed(
                title=f"Help: {command.name}",
                color=discord.Color.blue()
            )
            
            # Add command description
            if command.help:
                embed.description = command.help
            
            # Add usage information
            if command.signature:
                embed.add_field(name="Usage", value=f"`{ctx.prefix}{command.name} {command.signature}`")
            else:
                embed.add_field(name="Usage", value=f"`{ctx.prefix}{command.name}`")
            
            # Add aliases
            if command.aliases:
                embed.add_field(name="Aliases", value=", ".join([f"`{alias}`" for alias in command.aliases]))
            
            # Add cog information
            if command.cog:
                embed.add_field(name="Category", value=command.cog.__class__.__name__)
            
            embed.set_footer(text=f"Use {ctx.prefix}help to see all commands")
            
        else:
            # Show general help
            embed = discord.Embed(
                title=f"{self.bot.user.name} Help",
                description="A Discord music bot with various commands for playing music and more!",
                color=discord.Color.blue()
            )
            
            # Group commands by cog
            cogs = {}
            for cmd in self.bot.commands:
                if cmd.hidden:
                    continue
                
                cog_name = cmd.cog.__class__.__name__ if cmd.cog else "Uncategorized"
                if cog_name not in cogs:
                    cogs[cog_name] = []
                cogs[cog_name].append(cmd)
            
            # Add command categories
            for cog_name, commands_list in cogs.items():
                if not commands_list:
                    continue
                
                command_names = []
                for cmd in commands_list:
                    if cmd.aliases:
                        command_names.append(f"`{cmd.name}`")
                    else:
                        command_names.append(f"`{cmd.name}`")
                
                embed.add_field(
                    name=f"📁 {cog_name}",
                    value=", ".join(command_names),
                    inline=False
                )
            
            # Add footer with additional info
            embed.set_footer(text=f"Use {ctx.prefix}help <command> for more information about a specific command")
        
        await ctx.send(embed=embed)
    
    @commands.command(name="ping")
    async def ping(self, ctx: commands.Context):
        """Check the bot's latency."""
        latency = round(self.bot.latency * 1000)
        await ctx.send(f"🏓 Pong! Latency: {latency}ms")
    
    @commands.command(name="info", aliases=["botinfo"])
    async def info(self, ctx: commands.Context):
        """Show information about the bot."""
        embed = discord.Embed(
            title=f"{self.bot.user.name} Information",
            color=discord.Color.blue()
        )
        
        embed.add_field(name="Bot Name", value=self.bot.user.name)
        embed.add_field(name="Bot ID", value=str(self.bot.user.id))
        embed.add_field(name="Guilds", value=str(len(self.bot.guilds)))
        embed.add_field(name="Users", value=str(len(self.bot.users)))
        embed.add_field(name="Commands", value=str(len(self.bot.commands)))
        embed.add_field(name="Prefix", value=ctx.prefix)
        
        embed.set_thumbnail(url=self.bot.user.display_avatar.url if self.bot.user.display_avatar else None)
        embed.set_footer(text="Discord Music Bot")
        
        await ctx.send(embed=embed)


async def setup(bot: commands.Bot):
    """Setup function for the help cog."""
    await bot.add_cog(Help(bot))