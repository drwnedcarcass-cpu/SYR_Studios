import discord
from discord.ext import commands
import asyncio
from datetime import datetime, timedelta

class Moderation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.command()
    @commands.has_permissions(kick_members=True)
    async def kick(self, ctx, member: discord.Member, *, reason="No reason provided"):
        """Kick a member from the server"""
        try:
            await member.kick(reason=reason)
            
            embed = discord.Embed(
                title="✅ Member Kicked",
                color=0xf04747,
                timestamp=datetime.utcnow()
            )
            embed.add_field(name="User", value=f"{member.mention} ({member.id})", inline=False)
            embed.add_field(name="Moderator", value=ctx.author.mention, inline=False)
            embed.add_field(name="Reason", value=reason, inline=False)
            
            await ctx.send(embed=embed)
            
            # Try to DM the kicked user
            try:
                dm_embed = discord.Embed(
                    title="🚪 You were kicked",
                    description=f"You were kicked from **{ctx.guild.name}**",
                    color=0xf04747
                )
                dm_embed.add_field(name="Reason", value=reason, inline=False)
                dm_embed.add_field(name="Moderator", value=ctx.author.name, inline=False)
                await member.send(embed=dm_embed)
            except:
                pass
                
        except discord.Forbidden:
            await ctx.send("❌ I don't have permission to kick that user.")
        except Exception as e:
            await ctx.send(f"❌ An error occurred: {e}")

    @commands.command()
    @commands.has_permissions(ban_members=True)
    async def ban(self, ctx, member: discord.Member, *, reason="No reason provided"):
        """Ban a member from the server"""
        try:
            await member.ban(reason=reason, delete_message_days=0)
            
            embed = discord.Embed(
                title="🔨 Member Banned",
                color=0xf04747,
                timestamp=datetime.utcnow()
            )
            embed.add_field(name="User", value=f"{member.mention} ({member.id})", inline=False)
            embed.add_field(name="Moderator", value=ctx.author.mention, inline=False)
            embed.add_field(name="Reason", value=reason, inline=False)
            
            await ctx.send(embed=embed)
            
            # Try to DM the banned user
            try:
                dm_embed = discord.Embed(
                    title="🔨 You were banned",
                    description=f"You were banned from **{ctx.guild.name}**",
                    color=0xf04747
                )
                dm_embed.add_field(name="Reason", value=reason, inline=False)
                dm_embed.add_field(name="Moderator", value=ctx.author.name, inline=False)
                await member.send(embed=dm_embed)
            except:
                pass
                
        except discord.Forbidden:
            await ctx.send("❌ I don't have permission to ban that user.")
        except Exception as e:
            await ctx.send(f"❌ An error occurred: {e}")

    @commands.command()
    @commands.has_permissions(ban_members=True)
    async def unban(self, ctx, user_id: int, *, reason="No reason provided"):
        """Unban a user by ID"""
        try:
            user = await self.bot.fetch_user(user_id)
            await ctx.guild.unban(user, reason=reason)
            
            embed = discord.Embed(
                title="✅ User Unbanned",
                color=0x57f287,
                timestamp=datetime.utcnow()
            )
            embed.add_field(name="User", value=f"{user.mention} ({user.id})", inline=False)
            embed.add_field(name="Moderator", value=ctx.author.mention, inline=False)
            embed.add_field(name="Reason", value=reason, inline=False)
            
            await ctx.send(embed=embed)
            
        except discord.NotFound:
            await ctx.send("❌ User not found or not banned.")
        except discord.Forbidden:
            await ctx.send("❌ I don't have permission to unban that user.")
        except Exception as e:
            await ctx.send(f"❌ An error occurred: {e}")

    @commands.command()
    @commands.has_permissions(manage_messages=True)
    async def mute(self, ctx, member: discord.Member, *, reason="No reason provided"):
        """Mute a member in text channels"""
        try:
            muted_role = discord.utils.get(ctx.guild.roles, name="Muted")
            
            if not muted_role:
                # Create muted role if it doesn't exist
                muted_role = await ctx.guild.create_role(name="Muted")
                
                # Set permissions for all channels
                for channel in ctx.guild.channels:
                    await channel.set_permissions(muted_role, send_messages=False, speak=False)
            
            await member.add_roles(muted_role, reason=reason)
            
            embed = discord.Embed(
                title="🔇 Member Muted",
                color=0xfaa61a,
                timestamp=datetime.utcnow()
            )
            embed.add_field(name="User", value=f"{member.mention} ({member.id})", inline=False)
            embed.add_field(name="Moderator", value=ctx.author.mention, inline=False)
            embed.add_field(name="Reason", value=reason, inline=False)
            
            await ctx.send(embed=embed)
            
            # Try to DM the muted user
            try:
                dm_embed = discord.Embed(
                    title="🔇 You were muted",
                    description=f"You were muted in **{ctx.guild.name}**",
                    color=0xfaa61a
                )
                dm_embed.add_field(name="Reason", value=reason, inline=False)
                dm_embed.add_field(name="Moderator", value=ctx.author.name, inline=False)
                await member.send(embed=dm_embed)
            except:
                pass
                
        except discord.Forbidden:
            await ctx.send("❌ I don't have permission to mute that user.")
        except Exception as e:
            await ctx.send(f"❌ An error occurred: {e}")

    @commands.command()
    @commands.has_permissions(manage_messages=True)
    async def unmute(self, ctx, member: discord.Member, *, reason="No reason provided"):
        """Unmute a member"""
        try:
            muted_role = discord.utils.get(ctx.guild.roles, name="Muted")
            
            if muted_role and muted_role in member.roles:
                await member.remove_roles(muted_role, reason=reason)
                
                embed = discord.Embed(
                    title="🔊 Member Unmuted",
                    color=0x57f287,
                    timestamp=datetime.utcnow()
                )
                embed.add_field(name="User", value=f"{member.mention} ({member.id})", inline=False)
                embed.add_field(name="Moderator", value=ctx.author.mention, inline=False)
                embed.add_field(name="Reason", value=reason, inline=False)
                
                await ctx.send(embed=embed)
                
                # Try to DM the unmuted user
                try:
                    dm_embed = discord.Embed(
                        title="🔊 You were unmuted",
                        description=f"You were unmuted in **{ctx.guild.name}**",
                        color=0x57f287
                    )
                    dm_embed.add_field(name="Reason", value=reason, inline=False)
                    await member.send(embed=dm_embed)
                except:
                    pass
            else:
                await ctx.send("❌ User is not muted or muted role doesn't exist.")
                
        except discord.Forbidden:
            await ctx.send("❌ I don't have permission to unmute that user.")
        except Exception as e:
            await ctx.send(f"❌ An error occurred: {e}")

    @commands.command()
    @commands.has_permissions(manage_messages=True)
    async def clear(self, ctx, amount: int = 5):
        """Clear a specified number of messages"""
        if amount > 100:
            await ctx.send("❌ You can only clear up to 100 messages at once.")
            return
            
        try:
            deleted = await ctx.channel.purge(limit=amount + 1)  # +1 to include the command message
            
            embed = discord.Embed(
                title="🧹 Messages Cleared",
                description=f"Deleted {len(deleted) - 1} messages.",
                color=0x57f287,
                timestamp=datetime.utcnow()
            )
            embed.add_field(name="Moderator", value=ctx.author.mention, inline=False)
            embed.add_field(name="Channel", value=ctx.channel.mention, inline=False)
            
            message = await ctx.send(embed=embed)
            await asyncio.sleep(5)
            await message.delete()
            
        except discord.Forbidden:
            await ctx.send("❌ I don't have permission to delete messages.")
        except Exception as e:
            await ctx.send(f"❌ An error occurred: {e}")

    @commands.command()
    @commands.has_permissions(manage_nicknames=True)
    async def nick(self, ctx, member: discord.Member, *, nickname: str = None):
        """Change a member's nickname"""
        try:
            old_nick = member.nick or member.name
            await member.edit(nick=nickname)
            
            if nickname:
                embed = discord.Embed(
                    title="📝 Nickname Changed",
                    description=f"Changed **{old_nick}**'s nickname to **{nickname}**",
                    color=0x57f287,
                    timestamp=datetime.utcnow()
                )
            else:
                embed = discord.Embed(
                    title="📝 Nickname Reset",
                    description=f"Reset **{old_nick}**'s nickname",
                    color=0x57f287,
                    timestamp=datetime.utcnow()
                )
            
            embed.add_field(name="Moderator", value=ctx.author.mention, inline=False)
            await ctx.send(embed=embed)
            
        except discord.Forbidden:
            await ctx.send("❌ I don't have permission to change that user's nickname.")
        except Exception as e:
            await ctx.send(f"❌ An error occurred: {e}")

    @commands.command()
    @commands.has_permissions(manage_roles=True)
    async def role(self, ctx, action: str, member: discord.Member, *, role_name: str):
        """Add or remove a role from a member"""
        try:
            role = discord.utils.get(ctx.guild.roles, name=role_name)
            
            if not role:
                await ctx.send(f"❌ Role '{role_name}' not found.")
                return
            
            action = action.lower()
            if action in ["add", "give"]:
                await member.add_roles(role)
                embed = discord.Embed(
                    title="➕ Role Added",
                    description=f"Added **{role.name}** to {member.mention}",
                    color=0x57f287,
                    timestamp=datetime.utcnow()
                )
            elif action in ["remove", "take"]:
                await member.remove_roles(role)
                embed = discord.Embed(
                    title="➖ Role Removed",
                    description=f"Removed **{role.name}** from {member.mention}",
                    color=0xf04747,
                    timestamp=datetime.utcnow()
                )
            else:
                await ctx.send("❌ Please use 'add' or 'remove' as the action.")
                return
            
            embed.add_field(name="Moderator", value=ctx.author.mention, inline=False)
            await ctx.send(embed=embed)
            
        except discord.Forbidden:
            await ctx.send("❌ I don't have permission to manage that role.")
        except Exception as e:
            await ctx.send(f"❌ An error occurred: {e}")

    @commands.command()
    async def userinfo(self, ctx, member: discord.Member = None):
        """Get information about a user"""
        if not member:
            member = ctx.author
        
        embed = discord.Embed(
            title=f"👤 User Info: {member}",
            color=member.color,
            timestamp=datetime.utcnow()
        )
        
        embed.set_thumbnail(url=member.avatar.url if member.avatar else member.default_avatar.url)
        
        embed.add_field(name="ID", value=member.id, inline=True)
        embed.add_field(name="Display Name", value=member.display_name, inline=True)
        embed.add_field(name="Account Created", value=member.created_at.strftime("%Y-%m-%d %H:%M"), inline=True)
        embed.add_field(name="Joined Server", value=member.joined_at.strftime("%Y-%m-%d %H:%M"), inline=True)
        
        roles = [role.mention for role in member.roles[1:]]  # Exclude @everyone
        if roles:
            embed.add_field(name=f"Roles ({len(roles)})", value=", ".join(roles) if len(roles) < 10 else f"{len(roles)} roles", inline=False)
        
        embed.add_field(name="Status", value=str(member.status).title(), inline=True)
        embed.add_field(name="Is Bot", value="Yes" if member.bot else "No", inline=True)
        
        await ctx.send(embed=embed)

    @commands.command()
    @commands.has_permissions(manage_messages=True)
    async def warn(self, ctx, member: discord.Member, *, reason="No reason provided"):
        """Warn a member"""
        embed = discord.Embed(
            title="⚠️ Member Warned",
            color=0xfaa61a,
            timestamp=datetime.utcnow()
        )
        embed.add_field(name="User", value=f"{member.mention} ({member.id})", inline=False)
        embed.add_field(name="Moderator", value=ctx.author.mention, inline=False)
        embed.add_field(name="Reason", value=reason, inline=False)
        
        await ctx.send(embed=embed)
        
        # Try to DM the warned user
        try:
            dm_embed = discord.Embed(
                title="⚠️ You have been warned",
                description=f"You received a warning in **{ctx.guild.name}**",
                color=0xfaa61a
            )
            dm_embed.add_field(name="Reason", value=reason, inline=False)
            dm_embed.add_field(name="Moderator", value=ctx.author.name, inline=False)
            await member.send(embed=dm_embed)
        except:
            pass

def setup(bot):
    bot.add_cog(Moderation(bot))