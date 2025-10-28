from discord.ext import commands

def setup(bot):
    @bot.command()
    async def ping(ctx):
        """Check bot latency"""
        latency = round(bot.latency * 1000)
        await ctx.send(f"🏓 Pong! Latency: {latency}ms")