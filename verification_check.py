# verification_check.py
import discord
import asyncio

async def check_auth():
    print("🔐 AUTHENTICATION CHECK")
    print("=" * 40)
    
    token = input("Paste your bot token: ").strip()
    
    try:
        # Try to get basic bot info without full connection
        async with discord.Client() as client:
            await client.login(token)
            app_info = await client.application_info()
            print(f"✅ Bot belongs to: {app_info.owner}")
            print(f"✅ Bot name: {app_info.name}")
            print("✅ Account verification: OK")
            
    except discord.LoginFailure:
        print("❌ Login failed - token invalid")
    except discord.HTTPException as e:
        print(f"❌ HTTP error (possible rate limit): {e}")
    except Exception as e:
        print(f"❌ Other error: {e}")

asyncio.run(check_auth())