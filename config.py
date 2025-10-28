import os
from dotenv import load_dotenv

load_dotenv()

def get_env_variable(key, default=None):
    value = os.getenv(key)
    if value is not None:
        return value
    elif default is not None:
        return default
    else:
        raise ValueError(f"{key} not found in environment variables")

# Try to get token, but provide clear error messages
try:
    TOKEN = get_env_variable("DISCORD_BOT_TOKEN")
    if TOKEN == "your_actual_discord_bot_token_here" or not TOKEN:
        raise ValueError("Please set your actual Discord bot token in the .env file")
except ValueError as e:
    print(f"Configuration Error: {e}")
    TOKEN = None

GUILD_ID = get_env_variable("DISCORD_GUILD_ID", "0")
PREFIX = get_env_variable("PREFIX", "SYR/")
ROBLOX_COOKIE = get_env_variable("ROBLOX_COOKIE", "your_roblox_cookie_here")
MOD_LOG_CHANNEL = get_env_variable("MOD_LOG_CHANNEL", "mod-logs")
WELCOME_CHANNEL = get_env_variable("WELCOME_CHANNEL", "welcome")