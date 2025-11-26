"""
Role-based permission system for the Discord music bot.
"""

from typing import List, Optional
from functools import wraps
import discord
from discord.ext import commands

from .dao import GuildAdminRoleDAO
from .connection import get_db


class PermissionLevel:
    """Permission levels for commands."""
    EVERYONE = "everyone"
    ADMIN = "admin"
    SERVER_ADMIN = "server_admin"  # Discord server administrator


def has_permission(level: str = PermissionLevel.EVERYONE):
    """Decorator to check if a user has permission to use a command.
    
    Args:
        level: Required permission level
        
    Returns:
        Decorator function
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(self, ctx: commands.Context, *args, **kwargs):
            # Check permission based on level
            if not check_user_permission(ctx, level):
                if level == PermissionLevel.ADMIN:
                    await ctx.send("❌ This command requires admin privileges.")
                elif level == PermissionLevel.SERVER_ADMIN:
                    await ctx.send("❌ This command requires server administrator privileges.")
                else:
                    await ctx.send("❌ You don't have permission to use this command.")
                return
            
            return await func(self, ctx, *args, **kwargs)
        
        # Add permission level attribute to the command
        wrapper.__permission_level__ = level
        return wrapper
    return decorator


def check_user_permission(ctx: commands.Context, required_level: str) -> bool:
    """Check if a user has the required permission level.
    
    Args:
        ctx: Command context
        required_level: Required permission level
        
    Returns:
        bool: True if user has permission
    """
    # Everyone can use everyone-level commands
    if required_level == PermissionLevel.EVERYONE:
        return True
    
    # Check server admin permissions
    if required_level == PermissionLevel.SERVER_ADMIN:
        return ctx.author.guild_permissions.administrator
    
    # Check bot admin permissions
    if required_level == PermissionLevel.ADMIN:
        # Server admins always have bot admin permissions
        if ctx.author.guild_permissions.administrator:
            return True
        
        # Check configured admin roles
        with next(get_db()) as db:
            user_role_ids = [role.id for role in ctx.author.roles]
            return GuildAdminRoleDAO.is_admin(db, ctx.guild.id, user_role_ids)
    
    return False


class PermissionManager:
    """Manages permissions and role configuration."""
    
    @staticmethod
    async def add_admin_role(ctx: commands.Context, role: discord.Role) -> bool:
        """Add an admin role for the guild.
        
        Args:
            ctx: Command context
            role: Discord role to add as admin
            
        Returns:
            bool: True if role was added successfully
        """
        try:
            with next(get_db()) as db:
                GuildAdminRoleDAO.add_admin_role(
                    db, 
                    ctx.guild.id, 
                    role.id, 
                    role.name
                )
            return True
        except Exception as e:
            print(f"Error adding admin role: {e}")
            return False
    
    @staticmethod
    async def remove_admin_role(ctx: commands.Context, role: discord.Role) -> bool:
        """Remove an admin role from the guild.
        
        Args:
            ctx: Command context
            role: Discord role to remove from admin
            
        Returns:
            bool: True if role was removed successfully
        """
        try:
            with next(get_db()) as db:
                return GuildAdminRoleDAO.remove_admin_role(db, ctx.guild.id, role.id)
        except Exception as e:
            print(f"Error removing admin role: {e}")
            return False
    
    @staticmethod
    async def get_admin_roles(ctx: commands.Context) -> List[discord.Role]:
        """Get all admin roles for the guild.
        
        Args:
            ctx: Command context
            
        Returns:
            List[discord.Role]: List of admin role objects
        """
        try:
            with next(get_db()) as db:
                admin_roles = GuildAdminRoleDAO.get_admin_roles(db, ctx.guild.id)
                
                # Convert to discord.Role objects
                guild_roles = {role.id: role for role in ctx.guild.roles}
                return [
                    guild_roles[admin_role.role_id] 
                    for admin_role in admin_roles 
                    if admin_role.role_id in guild_roles
                ]
        except Exception as e:
            print(f"Error getting admin roles: {e}")
            return []
    
    @staticmethod
    def is_bot_admin(ctx: commands.Context) -> bool:
        """Check if a user has bot admin privileges.
        
        Args:
            ctx: Command context
            
        Returns:
            bool: True if user is a bot admin
        """
        return check_user_permission(ctx, PermissionLevel.ADMIN)
    
    @staticmethod
    def is_server_admin(ctx: commands.Context) -> bool:
        """Check if a user has server admin privileges.
        
        Args:
            ctx: Command context
            
        Returns:
            bool: True if user is a server admin
        """
        return check_user_permission(ctx, PermissionLevel.SERVER_ADMIN)