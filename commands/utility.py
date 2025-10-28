import discord
from discord.ext import commands
import platform
import psutil
from datetime import datetime

class Utility(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.command()
    async def serverinfo(self, ctx):
        """Display server information"""
        guild = ctx.guild
        
        embed = discord.Embed(
            title=f"🏠 {guild.name}",
            color=0x5865f2,
            timestamp=datetime.utcnow()
        )
        
        if guild.icon:
            embed.set_thumbnail(url=guild.icon.url)
        
        embed.add_field(name="👑 Owner", value=guild.owner.mention, inline=True)
        embed.add_field(name="🆔 Server ID", value=guild.id, inline=True)
        embed.add_field(name="📅 Created", value=guild.created_at.strftime("%Y-%m-%d"), inline=True)
        
        embed.add_field(name="👥 Members", value=guild.member_count, inline=True)
        embed.add_field(name="📊 Channels", value=len(guild.channels), inline=True)
        embed.add_field(name="😀 Emojis", value=len(guild.emojis), inline=True)
        
        embed.add_field(name="🤖 Roles", value=len(guild.roles), inline=True)
        embed.add_field(name="🌍 Region", value=str(guild.region).title(), inline=True)
        embed.add_field(name="🔐 Verification", value=str(guild.verification_level).title(), inline=True)
        
        if guild.banner:
            embed.set_image(url=guild.banner.url)
        
        await ctx.send(embed=embed)
    
    @commands.command()
    async def botinfo(self, ctx):
        """Display bot information"""
        embed = discord.Embed(
            title="🤖 Bot Information",
            color=0x5865f2,
            timestamp=datetime.utcnow()
        )
        
        # Bot stats
        guilds = len(self.bot.guilds)
        users = len(set(self.bot.get_all_members()))
        channels = sum(len(guild.channels) for guild in self.bot.guilds)
        
        # System info
        cpu_usage = psutil.cpu_percent()
        memory = psutil.virtual_memory()
        memory_usage = memory.percent
        
        embed.add_field(name="📊 Servers", value=guilds, inline=True)
        embed.add_field(name="👥 Total Users", value=users, inline=True)
        embed.add_field(name="📁 Total Channels", value=channels, inline=True)
        
        embed.add_field(name="🏓 Latency", value=f"{round(self.bot.latency * 1000)}ms", inline=True)
        embed.add_field(name="🖥️ CPU Usage", value=f"{cpu_usage}%", inline=True)
        embed.add_field(name="💾 Memory Usage", value=f"{memory_usage}%", inline=True)
        
        embed.add_field(name="🐍 Python Version", value=platform.python_version(), inline=True)
        embed.add_field(name="📚 Discord.py Version", value=discord.__version__, inline=True)
        embed.add_field(name="⏰ Uptime", value=self.get_uptime(), inline=True)
        
        await ctx.send(embed=embed)
    
    def get_uptime(self):
        """Calculate bot uptime"""
        delta = datetime.utcnow() - self.bot.start_time
        hours, remainder = divmod(int(delta.total_seconds()), 3600)
        minutes, seconds = divmod(remainder, 60)
        days, hours = divmod(hours, 24)
        
        if days:
            return f"{days}d {hours}h {minutes}m {seconds}s"
        else:
            return f"{hours}h {minutes}m {seconds}s"
    
    @commands.command()
    async def avatar(self, ctx, member: discord.Member = None):
        """Get a user's avatar"""
        if not member:
            member = ctx.author
        
        embed = discord.Embed(
            title=f"🖼️ {member.display_name}'s Avatar",
            color=member.color
        )
        
        if member.avatar:
            embed.set_image(url=member.avatar.url)
        else:
            embed.set_image(url=member.default_avatar.url)
        
        embed.add_field(name="Download", value=f"[Link]({member.avatar.url if member.avatar else member.default_avatar.url})", inline=True)
        
        await ctx.send(embed=embed)
    
    @commands.command()
    async def help(self, ctx):
        """Display help information"""
        embed = discord.Embed(
            title="📚 Bot Commands",
            description="Here are all the available commands:",
            color=0x5865f2
        )
        
        # Moderation commands
        moderation_commands = """
        `!kick <user> [reason]` - Kick a member
        `!ban <user> [reason]` - Ban a member
        `!unban <user_id> [reason]` - Unban a user
        `!mute <user> [reason]` - Mute a member
        `!unmute <user> [reason]` - Unmute a member
        `!clear [amount]` - Clear messages (default: 5)
        `!warn <user> [reason]` - Warn a member
        `!nick <user> [nickname]` - Change nickname
        `!role <add/remove> <user> <role>` - Manage roles
        """
        
        # Utility commands
        utility_commands = """
        `!ping` - Check bot latency
        `!userinfo [user]` - Get user information
        `!serverinfo` - Get server information
        `!botinfo` - Get bot statistics
        `!avatar [user]` - Get user's avatar
        `!help` - Show this message
        """
        
        embed.add_field(name="🛡️ Moderation", value=moderation_commands, inline=False)
        embed.add_field(name="🔧 Utility", value=utility_commands, inline=False)
        
        embed.set_footer(text="<> = required, [] = optional")
        
        await ctx.send(embed=embed)

def setup(bot):
    bot.add_cog(Utility(bot))