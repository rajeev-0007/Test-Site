"""
Admin commands for managing bot permissions and configuration.
"""

import discord
from discord.ext import commands

from ..utils.logger import get_logger
from ..database.permissions import has_permission, PermissionLevel, PermissionManager


class Admin(commands.Cog):
    """Admin commands for bot management and configuration."""
    
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.logger = get_logger("AdminCog")
    
    @commands.group(name="admin", invoke_without_command=True)
    @has_permission(PermissionLevel.ADMIN)
    async def admin(self, ctx: commands.Context):
        """Admin commands for bot management.
        
        Usage: !admin [subcommand]
        """
        embed = discord.Embed(
            title="🔧 Admin Commands",
            description="Commands for managing bot permissions and configuration",
            color=discord.Color.gold()
        )
        
        embed.add_field(
            name="Role Management",
            value="`!admin role add <role>` - Add admin role\n"
                  "`!admin role remove <role>` - Remove admin role\n"
                  "`!admin role list` - List admin roles",
            inline=False
        )
        
        embed.add_field(
            name="Bot Management",
            value="`!admin restart` - Restart the bot (admin only)\n"
                  "`!admin shutdown` - Shutdown the bot (admin only)",
            inline=False
        )
        
        embed.set_footer(text="Only users with admin privileges can use these commands.")
        
        await ctx.send(embed=embed)
    
    @admin.group(name="role", invoke_without_command=True)
    @has_permission(PermissionLevel.ADMIN)
    async def role(self, ctx: commands.Context):
        """Manage admin roles.
        
        Usage: !admin role [add|remove|list]
        """
        await ctx.send("Use `!admin role add <role>`, `!admin role remove <role>`, or `!admin role list`.")
    
    @role.command(name="add")
    @has_permission(PermissionLevel.ADMIN)
    async def add_admin_role(self, ctx: commands.Context, role: discord.Role):
        """Add a role as a bot admin.
        
        Args:
            role: Discord role to add as admin
        """
        try:
            success = await PermissionManager.add_admin_role(ctx, role)
            
            if success:
                embed = discord.Embed(
                    title="✅ Admin Role Added",
                    description=f"**{role.name}** is now a bot admin role.",
                    color=discord.Color.green()
                )
                embed.add_field(name="Role ID", value=str(role.id))
                embed.add_field(name="Members with role", value=str(len(role.members)))
                
                await ctx.send(embed=embed)
            else:
                await ctx.send("❌ Failed to add admin role. It might already be an admin role.")
                
        except Exception as e:
            self.logger.error(f"Error adding admin role: {e}")
            await ctx.send("❌ An error occurred while adding the admin role.")
    
    @role.command(name="remove")
    @has_permission(PermissionLevel.ADMIN)
    async def remove_admin_role(self, ctx: commands.Context, role: discord.Role):
        """Remove a role from bot admin.
        
        Args:
            role: Discord role to remove from admin
        """
        try:
            success = await PermissionManager.remove_admin_role(ctx, role)
            
            if success:
                embed = discord.Embed(
                    title="✅ Admin Role Removed",
                    description=f"**{role.name}** is no longer a bot admin role.",
                    color=discord.Color.green()
                )
                embed.add_field(name="Role ID", value=str(role.id))
                
                await ctx.send(embed=embed)
            else:
                await ctx.send("❌ This role is not an admin role.")
                
        except Exception as e:
            self.logger.error(f"Error removing admin role: {e}")
            await ctx.send("❌ An error occurred while removing the admin role.")
    
    @role.command(name="list")
    @has_permission(PermissionLevel.ADMIN)
    async def list_admin_roles(self, ctx: commands.Context):
        """List all admin roles for the server."""
        try:
            admin_roles = await PermissionManager.get_admin_roles(ctx)
            
            if not admin_roles:
                await ctx.send("📋 No admin roles configured. Server admins always have admin privileges.")
                return
            
            embed = discord.Embed(
                title="🔧 Admin Roles",
                description="Users with these roles have bot admin privileges:",
                color=discord.Color.blue()
            )
            
            for role in admin_roles:
                member_list = ""
                if len(role.members) <= 5:
                    member_list = ", ".join([member.mention for member in role.members])
                else:
                    member_list = f"{len(role.members)} members (too many to list)"
                
                embed.add_field(
                    name=f"**{role.name}**",
                    value=f"ID: {role.id}\nMembers: {member_list}",
                    inline=False
                )
            
            embed.add_field(
                name="Note",
                value="Server administrators (users with Discord's Administrator permission) always have admin privileges, regardless of role configuration.",
                inline=False
            )
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            self.logger.error(f"Error listing admin roles: {e}")
            await ctx.send("❌ An error occurred while listing admin roles.")
    
    @commands.command(name="checkadmin")
    @has_permission(PermissionLevel.EVERYONE)
    async def check_admin(self, ctx: commands.Context, user: discord.Member = None):
        """Check if a user has admin privileges.
        
        Args:
            user: User to check (defaults to command author)
        """
        if user is None:
            user = ctx.author
        
        is_admin = PermissionManager.is_bot_admin(ctx)
        
        if user == ctx.author:
            status = "You have" if is_admin else "You don't have"
        else:
            status = f"**{user.name}** has" if is_admin else f"**{user.name}** doesn't have"
        
        embed = discord.Embed(
            title="🔍 Admin Status Check",
            description=f"{status} bot admin privileges.",
            color=discord.Color.green() if is_admin else discord.Color.red()
        )
        
        # Show user's roles
        if user.roles:
            role_names = [role.name for role in user.roles if role.name != "@everyone"]
            embed.add_field(name="Roles", value=", ".join(role_names), inline=False)
        
        # Check if user has Discord admin permission
        has_discord_admin = user.guild_permissions.administrator
        embed.add_field(
            name="Discord Administrator", 
            value="✅ Yes" if has_discord_admin else "❌ No"
        )
        
        await ctx.send(embed=embed)
    
    @commands.command(name="restart")
    @has_permission(PermissionLevel.SERVER_ADMIN)
    async def restart_bot(self, ctx: commands.Context):
        """Restart the bot (requires Discord Server Administrator)."""
        embed = discord.Embed(
            title="🔄 Restarting Bot",
            description="The bot will restart in 5 seconds...",
            color=discord.Color.orange()
        )
        
        await ctx.send(embed=embed)
        
        # Give time for the message to be sent
        import asyncio
        await asyncio.sleep(5)
        
        # Close the bot - the process manager should restart it
        await self.bot.close()
    
    @commands.command(name="shutdown")
    @has_permission(PermissionLevel.SERVER_ADMIN)
    async def shutdown_bot(self, ctx: commands.Context):
        """Shutdown the bot (requires Discord Server Administrator)."""
        embed = discord.Embed(
            title="🛑 Shutting Down Bot",
            description="The bot will shutdown in 5 seconds...",
            color=discord.Color.red()
        )
        
        await ctx.send(embed=embed)
        
        # Give time for the message to be sent
        import asyncio
        await asyncio.sleep(5)
        
        # Close the bot
        await self.bot.close()


async def setup(bot: commands.Bot):
    """Setup function for the admin cog."""
    await bot.add_cog(Admin(bot))