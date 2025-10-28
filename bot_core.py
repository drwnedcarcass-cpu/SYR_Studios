import asyncio
import discord
from discord.ext import commands, tasks
from PyQt5.QtCore import QObject, pyqtSignal
import aiohttp
import json
import os
import random
import datetime
import time
import logging
from datetime import datetime, timedelta
from typing import Optional
from collections import defaultdict, Counter
from config import PREFIX, MOD_LOG_CHANNEL, WELCOME_CHANNEL

# Enhanced imports for new features
import psutil
import aiofiles
import chess
import chess.engine
import pyfiglet
from faker import Faker
import openai
import nltk
from textblob import TextBlob
import plotly.graph_objects as go
import plotly.express as px
from loguru import logger as loguru_logger
import geopy.geocoders
from geopy.distance import geodesic
import python_weather
import asyncio
import sqlalchemy as db
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import pandas as pd
import aiosqlite
from cryptography.fernet import Fernet
import bcrypt
import qdarkstyle
from plyer import notification
import emoji
import requests
from bs4 import BeautifulSoup
import yt_dlp as youtube_dl
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont
import io
import base64

# Download required NLTK data
try:
    nltk.download('vader_lexicon', quiet=True)
    from nltk.sentiment import SentimentIntensityAnalyzer
    sia = SentimentIntensityAnalyzer()
except:
    sia = None

# Initialize Faker
fake = Faker()

# ==================== ENHANCED LOGGING SETUP ====================
def setup_logging():
    """Setup advanced logging with loguru"""
    loguru_logger.add("bot.log", rotation="10 MB", retention="10 days", level="INFO")
    return loguru_logger

logger = setup_logging()

# ==================== DATABASE SETUP ====================
Base = declarative_base()

class UserStats(Base):
    __tablename__ = 'user_stats'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.BigInteger, unique=True)
    messages_sent = db.Column(db.Integer, default=0)
    commands_used = db.Column(db.Integer, default=0)
    xp = db.Column(db.Integer, default=0)
    level = db.Column(db.Integer, default=1)
    last_active = db.Column(db.DateTime, default=datetime.utcnow)

class GuildSettings(Base):
    __tablename__ = 'guild_settings'
    id = db.Column(db.Integer, primary_key=True)
    guild_id = db.Column(db.BigInteger, unique=True)
    welcome_channel = db.Column(db.String, default="welcome")
    mod_log = db.Column(db.String, default="mod-logs")
    auto_mod = db.Column(db.Boolean, default=True)

# ==================== WEB DASHBOARD ====================
class WebDashboard:
    """Simple web dashboard for bot monitoring"""
    def __init__(self, bot_core):
        self.bot_core = bot_core
        self.stats = {
            'start_time': datetime.now(),
            'messages_processed': 0,
            'commands_executed': 0,
            'errors': 0,
            'games_played': 0,
            'ai_responses': 0
        }
    
    def get_stats(self):
        """Get current bot statistics"""
        bot_ready = self.bot_core.bot.is_ready() if hasattr(self.bot_core, 'bot') and self.bot_core.bot else False
        roblox_connected = (hasattr(self.bot_core, 'roblox_client') and 
                           self.bot_core.roblox_client and 
                           self.bot_core.roblox_client.user_id is not None)
        
        return {
            **self.stats,
            'uptime': str(datetime.now() - self.stats['start_time']),
            'discord_connected': bot_ready,
            'roblox_connected': roblox_connected,
            'servers': len(self.bot_core.bot.guilds) if bot_ready else 0,
            'whitelisted_users': len(self.bot_core.whitelist) if hasattr(self.bot_core, 'whitelist') else 0,
            'user_balances': len(self.bot_core.economy.user_currency) if hasattr(self.bot_core, 'economy') else 0,
            'active_games': len(self.bot_core.chess_games.active_games) if hasattr(self.bot_core, 'chess_games') else 0
        }
    
    def log_command(self, command_name):
        """Log command execution"""
        self.stats['commands_executed'] += 1
        logger.info(f"Command executed: {command_name}")
    
    def log_message(self):
        """Log message processing"""
        self.stats['messages_processed'] += 1
    
    def log_error(self):
        """Log error"""
        self.stats['errors'] += 1
    
    def log_game(self):
        """Log game played"""
        self.stats['games_played'] += 1
    
    def log_ai_response(self):
        """Log AI response"""
        self.stats['ai_responses'] += 1

# ==================== ENHANCED ECONOMY SYSTEM ====================
class EnhancedEconomySystem:
    """Virtual economy system with enhanced features"""
    def __init__(self):
        self.user_currency = defaultdict(int)
        self.user_inventory = defaultdict(dict)
        self.daily_cooldowns = {}
        self.work_cooldowns = {}
        self.crime_cooldowns = {}
        
        # Enhanced shop with more items
        self.shop_items = {
            'color_role': {'name': '🎨 Custom Color Role', 'price': 500, 'description': 'Get a custom colored role'},
            'nickname_change': {'name': '📛 Custom Nickname', 'price': 300, 'description': 'Change your nickname once'},
            'emoji_slot': {'name': '😀 Custom Emoji Slot', 'price': 1000, 'description': 'Add a custom emoji to server'},
            'boost_reward': {'name': '✨ Booster Reward', 'price': 200, 'description': 'Special role for server boosters'},
            'lottery_ticket': {'name': '🎫 Lottery Ticket', 'price': 50, 'description': 'Chance to win big!'},
            'mystery_box': {'name': '📦 Mystery Box', 'price': 100, 'description': 'Random item inside!'},
            'fishing_rod': {'name': '🎣 Fishing Rod', 'price': 150, 'description': 'Go fishing for rewards'},
            'mining_pick': {'name': '⛏️ Mining Pick', 'price': 200, 'description': 'Mine for resources'}
        }
        
        # Jobs system
        self.jobs = {
            'programmer': {'name': '💻 Programmer', 'salary': 100, 'cooldown': 3600},
            'designer': {'name': '🎨 Designer', 'salary': 80, 'cooldown': 2700},
            'streamer': {'name': '📺 Streamer', 'salary': 120, 'cooldown': 7200},
            'chef': {'name': '👨‍🍳 Chef', 'salary': 70, 'cooldown': 1800},
            'musician': {'name': '🎵 Musician', 'salary': 90, 'cooldown': 5400}
        }
        
        self.user_jobs = {}
    
    def get_balance(self, user_id):
        return self.user_currency.get(user_id, 0)
    
    def add_money(self, user_id, amount):
        self.user_currency[user_id] += amount
        return self.user_currency[user_id]
    
    def remove_money(self, user_id, amount):
        if self.user_currency.get(user_id, 0) >= amount:
            self.user_currency[user_id] -= amount
            return True
        return False
    
    def can_claim_daily(self, user_id):
        last_claim = self.daily_cooldowns.get(user_id)
        if not last_claim:
            return True
        return (datetime.now() - last_claim).days >= 1
    
    def claim_daily(self, user_id):
        if self.can_claim_daily(user_id):
            reward = random.randint(80, 150)
            self.user_currency[user_id] += reward
            self.daily_cooldowns[user_id] = datetime.now()
            return reward
        return None
    
    def can_work(self, user_id):
        last_work = self.work_cooldowns.get(user_id)
        if not last_work:
            return True
        job = self.user_jobs.get(user_id, 'programmer')
        cooldown = self.jobs[job]['cooldown']
        return (datetime.now() - last_work).total_seconds() >= cooldown
    
    def work(self, user_id):
        if not self.can_work(user_id):
            return None
        
        job = self.user_jobs.get(user_id, 'programmer')
        salary = self.jobs[job]['salary']
        bonus = random.randint(0, salary // 2)
        total = salary + bonus
        
        self.user_currency[user_id] += total
        self.work_cooldowns[user_id] = datetime.now()
        return {'job': job, 'salary': salary, 'bonus': bonus, 'total': total}
    
    def commit_crime(self, user_id):
        if user_id in self.crime_cooldowns:
            time_since = (datetime.now() - self.crime_cooldowns[user_id]).total_seconds()
            if time_since < 7200:  # 2 hour cooldown
                return None
        
        crimes = [
            {'name': 'Bank Robbery', 'success_rate': 0.3, 'reward': 500, 'fail_penalty': 200},
            {'name': 'Jewelry Heist', 'success_rate': 0.5, 'reward': 300, 'fail_penalty': 150},
            {'name': 'Car Theft', 'success_rate': 0.7, 'reward': 200, 'fail_penalty': 100},
            {'name': 'Shop Robbery', 'success_rate': 0.8, 'reward': 100, 'fail_penalty': 50}
        ]
        
        crime = random.choice(crimes)
        success = random.random() < crime['success_rate']
        
        if success:
            self.user_currency[user_id] += crime['reward']
            self.crime_cooldowns[user_id] = datetime.now()
            return {'success': True, 'crime': crime['name'], 'reward': crime['reward']}
        else:
            penalty = min(crime['fail_penalty'], self.user_currency.get(user_id, 0))
            self.user_currency[user_id] -= penalty
            self.crime_cooldowns[user_id] = datetime.now()
            return {'success': False, 'crime': crime['name'], 'penalty': penalty}
    
    def get_leaderboard(self, limit=10):
        sorted_users = sorted(self.user_currency.items(), key=lambda x: x[1], reverse=True)
        return sorted_users[:limit]

# ==================== AI CHAT SYSTEM ====================
class AIChatSystem:
    """AI-powered chat and moderation system"""
    def __init__(self):
        self.chat_history = defaultdict(list)
        self.conversation_context = defaultdict(dict)
        
    async def generate_response(self, message, user_id, context=""):
        """Generate AI response using various techniques"""
        try:
            # Simple rule-based responses for common patterns
            lower_msg = message.lower()
            
            # Greetings
            if any(word in lower_msg for word in ['hello', 'hi', 'hey', 'greetings']):
                responses = ["Hello there! 👋", "Hi! How can I help you?", "Hey! What's up?"]
                return random.choice(responses)
            
            # Questions about the bot
            if any(word in lower_msg for word in ['who are you', 'what are you']):
                return "I'm an AI-powered Discord bot with advanced features! 🤖"
            
            # Weather queries
            if 'weather' in lower_msg:
                return "I can check weather! Use `!weather <city>` to get current weather info."
            
            # Sentiment analysis
            if sia:
                sentiment = sia.polarity_scores(message)
                if sentiment['compound'] > 0.5:
                    return "That sounds positive! 😊"
                elif sentiment['compound'] < -0.5:
                    return "I'm here if you need to talk. 💭"
            
            # TextBlob for more advanced text processing
            blob = TextBlob(message)
            
            # If it's a question
            if blob.sentiment.polarity > 0.1 and '?' in message:
                responses = [
                    "That's an interesting question!",
                    "I'm not sure, but that's a great question to think about.",
                    "Hmm, let me ponder that for a moment...",
                    "Interesting question! What do you think?"
                ]
                return random.choice(responses)
            
            # Default creative response
            creative_responses = [
                "That's fascinating! Tell me more.",
                "I see what you mean!",
                "Interesting perspective!",
                "I'm learning from our conversation!",
                "That gives me something to think about!",
                "You have a unique way of looking at things!"
            ]
            return random.choice(creative_responses)
            
        except Exception as e:
            logger.error(f"AI response error: {e}")
            return "I'm here! How can I assist you today? 🤖"

    async def analyze_sentiment(self, text):
        """Analyze text sentiment"""
        if sia:
            return sia.polarity_scores(text)
        return {'compound': 0, 'pos': 0, 'neu': 0, 'neg': 0}

# ==================== GAME SYSTEMS ====================
class ChessGame:
    """Chess game system"""
    def __init__(self):
        self.active_games = {}
        
    def start_game(self, channel_id, player1_id, player2_id):
        board = chess.Board()
        self.active_games[channel_id] = {
            'board': board,
            'players': [player1_id, player2_id],
            'current_turn': player1_id,
            'start_time': datetime.now()
        }
        return board
    
    def make_move(self, channel_id, player_id, move):
        if channel_id not in self.active_games:
            return False, "No active game in this channel"
        
        game = self.active_games[channel_id]
        if game['current_turn'] != player_id:
            return False, "It's not your turn"
        
        try:
            chess_move = game['board'].parse_san(move)
            if chess_move in game['board'].legal_moves:
                game['board'].push(chess_move)
                # Switch turns
                game['current_turn'] = game['players'][1] if game['current_turn'] == game['players'][0] else game['players'][0]
                return True, game['board']
            else:
                return False, "Illegal move"
        except ValueError:
            return False, "Invalid move format"

class MiniGameSystem:
    """Various mini-games"""
    def __init__(self):
        self.trivia_questions = [
            {
                "question": "What is the capital of France?",
                "options": ["London", "Berlin", "Paris", "Madrid"],
                "answer": 2
            },
            {
                "question": "Which planet is known as the Red Planet?",
                "options": ["Venus", "Mars", "Jupiter", "Saturn"],
                "answer": 1
            },
            {
                "question": "What is the largest mammal?",
                "options": ["Elephant", "Blue Whale", "Giraffe", "Polar Bear"],
                "answer": 1
            }
        ]
        
    async def trivia_game(self):
        """Get a random trivia question"""
        return random.choice(self.trivia_questions)
    
    async def word_scramble(self):
        """Generate a word scramble game"""
        words = ["python", "discord", "programming", "computer", "keyboard", "developer"]
        word = random.choice(words)
        scrambled = ''.join(random.sample(word, len(word)))
        return {"scrambled": scrambled, "answer": word}
    
    async def number_guessing(self):
        """Generate a number guessing game"""
        number = random.randint(1, 100)
        return {"number": number, "range": "1-100"}

# ==================== MEDIA PROCESSING ====================
class MediaProcessor:
    """Image and media processing utilities"""
    
    @staticmethod
    async def create_meme(image_url, top_text, bottom_text):
        """Create a meme from an image"""
        try:
            response = requests.get(image_url)
            img = Image.open(io.BytesIO(response.content))
            
            # Resize if too large
            if img.size[0] > 500:
                img = img.resize((500, int(img.size[1] * 500 / img.size[0])))
            
            draw = ImageDraw.Draw(img)
            
            # Try to load font, fallback to default
            try:
                font = ImageFont.truetype("arial.ttf", 20)
            except:
                font = ImageFont.load_default()
            
            # Add top text
            if top_text:
                bbox = draw.textbbox((0, 0), top_text, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                x = (img.width - text_width) / 2
                draw.text((x, 10), top_text, font=font, fill="white", stroke_width=2, stroke_fill="black")
            
            # Add bottom text
            if bottom_text:
                bbox = draw.textbbox((0, 0), bottom_text, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                x = (img.width - text_width) / 2
                y = img.height - text_height - 10
                draw.text((x, y), bottom_text, font=font, fill="white", stroke_width=2, stroke_fill="black")
            
            # Convert to bytes
            img_byte_arr = io.BytesIO()
            img.save(img_byte_arr, format='PNG')
            img_byte_arr.seek(0)
            
            return img_byte_arr
            
        except Exception as e:
            logger.error(f"Meme creation error: {e}")
            return None
    
    @staticmethod
    async def apply_filter(image_url, filter_type):
        """Apply image filters"""
        try:
            response = requests.get(image_url)
            img = Image.open(io.BytesIO(response.content))
            
            if filter_type == "blur":
                img = img.filter(ImageFilter.BLUR)
            elif filter_type == "contour":
                img = img.filter(ImageFilter.CONTOUR)
            elif filter_type == "edges":
                img = img.filter(ImageFilter.FIND_EDGES)
            elif filter_type == "grayscale":
                img = img.convert('L')
            elif filter_type == "invert":
                img = Image.eval(img, lambda x: 255 - x)
            
            img_byte_arr = io.BytesIO()
            img.save(img_byte_arr, format='PNG')
            img_byte_arr.seek(0)
            
            return img_byte_arr
            
        except Exception as e:
            logger.error(f"Filter application error: {e}")
            return None

# ==================== WEB SCRAPING & UTILITIES ====================
class WebUtils:
    """Web scraping and utility functions"""
    
    @staticmethod
    async def get_weather(city: str):
        """Get weather information for a city"""
        try:
            async with python_weather.Client(unit=python_weather.METRIC) as client:
                weather = await client.get(city)
                return {
                    'city': city,
                    'temperature': weather.current.temperature,
                    'description': weather.current.description,
                    'humidity': weather.current.humidity,
                    'wind_speed': weather.current.wind_speed
                }
        except Exception as e:
            logger.error(f"Weather error: {e}")
            return None
    
    @staticmethod
    async def get_random_fact():
        """Get a random interesting fact"""
        facts = [
            "Honey never spoils. Archaeologists have found pots of honey in ancient Egyptian tombs that are over 3,000 years old and still perfectly good to eat.",
            "Octopuses have three hearts.",
            "A day on Venus is longer than a year on Venus.",
            "The shortest war in history was between Britain and Zanzibar in 1896. Zanzibar surrendered after 38 minutes.",
            "Bananas are berries, but strawberries aren't."
        ]
        return random.choice(facts)
    
    @staticmethod
    async def get_joke():
        """Get a random joke"""
        jokes = [
            "Why don't scientists trust atoms? Because they make up everything!",
            "Why did the scarecrow win an award? He was outstanding in his field!",
            "Why don't eggs tell jokes? They'd crack each other up!",
            "What do you call a fake noodle? An impasta!",
            "Why did the math book look so sad? Because it had too many problems!"
        ]
        return random.choice(jokes)

# ==================== ROBLOX CLIENT ====================
class RobloxClient:
    def __init__(self, roblosecurity):
        self.roblosecurity = roblosecurity
        self.session = None
        self.user_id = None
        self.username = None
        self.csrf_token = None
        self.connector = None

    async def authenticate(self):
        """Authenticate with Roblox"""
        try:
            self.connector = aiohttp.TCPConnector(limit=30, keepalive_timeout=30, ssl=True)
            timeout = aiohttp.ClientTimeout(total=30)
            self.session = aiohttp.ClientSession(
                connector=self.connector,
                timeout=timeout,
                headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            )
            
            self.session.cookie_jar.update_cookies({'.ROBLOSECURITY': self.roblosecurity})
            
            logger.info("🔐 Attempting Roblox authentication...")
            
            # Get CSRF token
            async with self.session.post('https://auth.roblox.com/v2/logout') as response:
                if 'x-csrf-token' in response.headers:
                    self.csrf_token = response.headers['x-csrf-token']
                    logger.info(f"✅ Got CSRF token: {self.csrf_token[:20]}...")
                else:
                    logger.error("❌ Failed to get CSRF token")
                    await self.close_session()
                    return False
            
            # Get user info
            async with self.session.get('https://users.roblox.com/v1/users/authenticated', timeout=timeout) as response:
                if response.status == 200:
                    data = await response.json()
                    self.user_id = data['id']
                    self.username = data['name']
                    logger.info(f"✅ Roblox authenticated as: {self.username} (ID: {self.user_id})")
                    return True
                else:
                    logger.error(f"❌ Roblox auth failed with status: {response.status}")
                    await self.close_session()
                    return False
                    
        except Exception as e:
            logger.error(f"❌ Roblox auth error: {e}")
            await self.close_session()
            return False

    async def close_session(self):
        if self.session:
            await self.session.close()
            self.session = None
        if self.connector:
            await self.connector.close()
            self.connector = None

    async def is_authenticated(self):
        return self.user_id is not None and self.session is not None

    async def send_message_to_username(self, target_username, message):
        """Send message to user by username"""
        try:
            logger.info(f"🔍 Looking up Roblox user: {target_username}")
            
            if not await self.is_authenticated():
                logger.error("❌ Roblox client not authenticated")
                return False

            timeout = aiohttp.ClientTimeout(total=15)
            async with self.session.get(
                f'https://users.roblox.com/v1/usernames/users',
                params={'usernames': [target_username]},
                timeout=timeout
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    if data.get('data') and len(data['data']) > 0:
                        target_id = data['data'][0]['id']
                        target_name = data['data'][0]['name']
                        logger.info(f"✅ Found user: {target_name} (ID: {target_id})")
                        return await self.send_message_correct_api(target_id, message)
                    else:
                        logger.error(f"❌ User {target_username} not found")
                        return False
                else:
                    logger.error(f"❌ User lookup failed with status: {response.status}")
                    return False
                    
        except Exception as e:
            logger.error(f"❌ Send message error: {e}")
            return False

    async def send_message_correct_api(self, target_id, message):
        """Send private message using Roblox API"""
        try:
            logger.info(f"📨 Sending message to user ID: {target_id}")
            
            url = "https://privatemessages.roblox.com/v1/messages/send"
            payload = {
                'subject': 'Message from Discord Bot',
                'body': message,
                'recipientId': target_id
            }
            
            timeout = aiohttp.ClientTimeout(total=15)
            async with self.session.post(url,
                headers={
                    'X-CSRF-TOKEN': self.csrf_token,
                    'Content-Type': 'application/json',
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                    'Accept': 'application/json'
                },
                json=payload,
                timeout=timeout
            ) as response:
                
                response_text = await response.text()
                logger.info(f"📡 Response status: {response.status}")
                
                if response.status == 200:
                    logger.info("✅ Message sent successfully!")
                    return True
                elif response.status == 403:
                    logger.error("❌ 403 Forbidden - User has private messages disabled")
                    return False
                elif response.status == 400:
                    logger.error("❌ 400 Bad Request - Invalid parameters")
                    return False
                elif response.status == 401:
                    logger.error("❌ 401 Unauthorized - Authentication failed")
                    return False
                elif response.status == 429:
                    logger.error("❌ 429 Rate Limited - Too many requests")
                    return False
                else:
                    logger.error(f"❌ Message send failed with status {response.status}")
                    return False
                    
        except Exception as e:
            logger.error(f"❌ Message send error: {e}")
            return False

    async def get_friends(self):
        """Get friends list"""
        try:
            if not await self.is_authenticated():
                return []
                
            timeout = aiohttp.ClientTimeout(total=10)
            async with self.session.get(
                f'https://friends.roblox.com/v1/users/{self.user_id}/friends',
                timeout=timeout
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    friends = [friend['name'] for friend in data['data']]
                    logger.info(f"✅ Found {len(friends)} friends")
                    return friends
                else:
                    logger.error(f"❌ Get friends failed with status: {response.status}")
                    return []
        except Exception as e:
            logger.error(f"❌ Get friends error: {e}")
            return []

# ==================== ENHANCED BOT CORE ====================
class EnhancedBotCore(QObject):
    # Discord signals
    update_server_channels = pyqtSignal(list)
    update_dm_channels = pyqtSignal(list)
    update_server_members = pyqtSignal(list)
    new_message = pyqtSignal(str, str, str, str)
    connection_status = pyqtSignal(bool)
    server_emojis_updated = pyqtSignal(list)
    dm_created = pyqtSignal(str)
    
    # Roblox signals
    roblox_connected = pyqtSignal(bool, str)
    roblox_message_sent = pyqtSignal(str, str)
    roblox_status = pyqtSignal(str)
    roblox_friends_updated = pyqtSignal(list)
    
    # New signals for enhanced features
    game_started = pyqtSignal(str, str, str)  # game_type, player1, player2
    game_updated = pyqtSignal(str, str)  # game_id, update_data
    ai_response = pyqtSignal(str, str)  # user_id, response
    
    def __init__(self):
        super().__init__()
        # Enhanced intents
        intents = discord.Intents.all()
        
        # FLEXIBLE WHITELIST SYSTEM
        self.whitelist = set([
            1253728438192177216,843223906243969074  # REPLACE WITH YOUR DISCORD USER ID
        ])
        
        # CONFIGURABLE COMMAND ACCESS
        self.whitelist_commands = {
            # Moderation commands (require whitelist)
            'kick': True,
            'ban': True,
            'unban': True,
            'mute': True,
            'unmute': True,
            'clear': True,
            'warn': True,
            'warnings': True,
            'clearwarns': True,
            'lock': True,
            'unlock': True,
            'slowmode': True,
            'nick': True,
            
            # Settings commands (require whitelist)
            'whitelist': True,
            'automod': True,
            'welcome': True,
            'commandaccess': True,
            
            # Public commands (no whitelist required)
            'help': False,
            'myid': False,
            'ping': False,
            'userinfo': False,
            'serverinfo': False,
            'avatar': False,
            'botinfo': False,
            'roleinfo': False,
            'emojis': False,
            '8ball': False,
            'coinflip': False,
            'roll': False,
            'choose': False,
            'meme': False,
            'say': True,
            'embed': True,
            
            # Economy commands (public)
            'balance': False,
            'daily': False,
            'leaderboard': False,
            'shop': False,
            'buy': False,
            'work': False,
            'crime': False,
            'jobs': False,
            
            # Game commands (public)
            'chess': False,
            'trivia': False,
            'scramble': False,
            
            # AI commands (public)
            'ai': False,
            'sentiment': False,
            
            # Media commands (public)
            'ascii': False,
            'fact': False,
            'joke': False,
            'weather': False,
            'userstats': False,
            'serverstats': False,
            
            # Default for any new commands
            '__default__': False
        }
        
        # Custom prefix handler with auto-hide
        def get_prefix(bot, message):
            prefixes = [PREFIX, PREFIX.lower(), PREFIX.capitalize()]
            return commands.when_mentioned_or(*prefixes)(bot, message)
        
        self.bot = commands.Bot(
            command_prefix=get_prefix, 
            intents=intents, 
            case_insensitive=True,
            help_command=None,
            activity=discord.Activity(type=discord.ActivityType.watching, name="SYR/help")
        )
        self.bot.start_time = datetime.utcnow()
        
        # Enhanced data storage
        self.server_emojis = []
        self.server_members = []
        self.roblox_client = None
        self.bot_loop = None
        
        # Advanced data tracking
        self.message_history = {}
        self.dm_history = {}
        self.user_warnings = defaultdict(list)
        self.muted_users = {}
        self.temp_bans = {}
        self.message_stats = Counter()
        self.user_activity = defaultdict(lambda: {'messages': 0, 'last_active': None})
        self.auto_mod_enabled = True
        self.welcome_enabled = True
        
        # New enhanced systems
        self.web_dashboard = WebDashboard(self)
        self.economy = EnhancedEconomySystem()
        self.ai_chat = AIChatSystem()
        self.chess_games = ChessGame()
        self.mini_games = MiniGameSystem()
        self.media_processor = MediaProcessor()
        self.web_utils = WebUtils()
        
        self.setup_events()
        self.setup_enhanced_commands()

    def setup_enhanced_commands(self):
        """Setup enhanced commands with all new features"""
        
        # ========== AI & CHAT COMMANDS ==========
        @self.bot.command(name='ai')
        async def ai_chat_cmd(ctx, *, message):
            """Chat with AI"""
            response = await self.ai_chat.generate_response(message, ctx.author.id)
            embed = discord.Embed(title="🤖 AI Response", description=response, color=0x5865f2)
            await ctx.send(embed=embed)
            self.web_dashboard.log_ai_response()
        
        @self.bot.command(name='sentiment')
        async def sentiment_cmd(ctx, *, text):
            """Analyze text sentiment"""
            sentiment = await self.ai_chat.analyze_sentiment(text)
            embed = discord.Embed(title="📊 Sentiment Analysis", color=0x5865f2)
            embed.add_field(name="Positive", value=f"{sentiment['pos']:.2f}", inline=True)
            embed.add_field(name="Neutral", value=f"{sentiment['neu']:.2f}", inline=True)
            embed.add_field(name="Negative", value=f"{sentiment['neg']:.2f}", inline=True)
            embed.add_field(name="Compound", value=f"{sentiment['compound']:.2f}", inline=True)
            await ctx.send(embed=embed)
        
        # ========== GAME COMMANDS ==========
        @self.bot.command(name='chess')
        async def chess_cmd(ctx, action: str = None, *, move: str = None):
            """Play chess with someone"""
            if action == "start":
                if len(ctx.message.mentions) == 0:
                    await ctx.send("Please mention someone to play with!")
                    return
                opponent = ctx.message.mentions[0]
                board = self.chess_games.start_game(ctx.channel.id, ctx.author.id, opponent.id)
                embed = discord.Embed(title="♟️ Chess Game Started", color=0x2e8b57)
                embed.add_field(name="Players", value=f"{ctx.author.mention} vs {opponent.mention}", inline=False)
                embed.add_field(name="Current Turn", value=ctx.author.mention, inline=False)
                embed.add_field(name="Board", value=f"```\n{board}\n```", inline=False)
                await ctx.send(embed=embed)
                self.web_dashboard.log_game()
                
            elif action == "move" and move:
                success, result = self.chess_games.make_move(ctx.channel.id, ctx.author.id, move)
                if success:
                    embed = discord.Embed(title="♟️ Chess Move", color=0x2e8b57)
                    embed.add_field(name="Move", value=move, inline=False)
                    embed.add_field(name="Board", value=f"```\n{result}\n```", inline=False)
                    if result.is_checkmate():
                        embed.add_field(name="Result", value="Checkmate! 🏆", inline=False)
                    elif result.is_stalemate():
                        embed.add_field(name="Result", value="Stalemate! 🤝", inline=False)
                    await ctx.send(embed=embed)
                else:
                    await ctx.send(f"❌ {result}")
            else:
                await ctx.send("Usage: `!chess start @opponent` or `!chess move <move>`")
        
        @self.bot.command(name='trivia')
        async def trivia_cmd(ctx):
            """Play trivia game"""
            question = await self.mini_games.trivia_game()
            embed = discord.Embed(title="🎯 Trivia Time!", color=0xffd700)
            embed.add_field(name="Question", value=question["question"], inline=False)
            options_text = "\n".join([f"{i+1}. {opt}" for i, opt in enumerate(question["options"])])
            embed.add_field(name="Options", value=options_text, inline=False)
            embed.set_footer(text="Reply with the number of your answer!")
            await ctx.send(embed=embed)
            self.web_dashboard.log_game()
        
        @self.bot.command(name='scramble')
        async def scramble_cmd(ctx):
            """Word scramble game"""
            game = await self.mini_games.word_scramble()
            embed = discord.Embed(title="🔤 Word Scramble", color=0x5865f2)
            embed.add_field(name="Scrambled Word", value=f"`{game['scrambled']}`", inline=False)
            embed.set_footer(text="Can you unscramble this word?")
            await ctx.send(embed=embed)
            self.web_dashboard.log_game()
        
        # ========== ECONOMY ENHANCEMENTS ==========
        @self.bot.command(name='work')
        async def work_cmd(ctx):
            """Work to earn money"""
            result = self.economy.work(ctx.author.id)
            if result:
                embed = discord.Embed(title="💼 Work Completed", color=0x57f287)
                embed.add_field(name="Job", value=self.economy.jobs[result['job']]['name'], inline=False)
                embed.add_field(name="Salary", value=f"🪙 {result['salary']}", inline=True)
                embed.add_field(name="Bonus", value=f"🪙 {result['bonus']}", inline=True)
                embed.add_field(name="Total Earned", value=f"🪙 {result['total']}", inline=False)
                embed.add_field(name="New Balance", value=f"🪙 {self.economy.get_balance(ctx.author.id)}", inline=False)
                await ctx.send(embed=embed)
            else:
                job = self.economy.user_jobs.get(ctx.author.id, 'programmer')
                cooldown = self.economy.jobs[job]['cooldown']
                last_work = self.economy.work_cooldowns.get(ctx.author.id)
                if last_work:
                    remaining = cooldown - (datetime.now() - last_work).total_seconds()
                    hours = int(remaining // 3600)
                    minutes = int((remaining % 3600) // 60)
                    await ctx.send(f"❌ You need to rest! Come back in {hours}h {minutes}m")
                else:
                    await ctx.send("❌ You don't have a job! Use `!jobs` to see available jobs.")
        
        @self.bot.command(name='crime')
        async def crime_cmd(ctx):
            """Commit a crime (risky!)"""
            result = self.economy.commit_crime(ctx.author.id)
            if result:
                if result['success']:
                    embed = discord.Embed(title="💰 Crime Successful!", color=0x57f287)
                    embed.add_field(name="Crime", value=result['crime'], inline=False)
                    embed.add_field(name="Reward", value=f"🪙 {result['reward']}", inline=False)
                    embed.add_field(name="New Balance", value=f"🪙 {self.economy.get_balance(ctx.author.id)}", inline=False)
                else:
                    embed = discord.Embed(title="🚨 Crime Failed!", color=0xf04747)
                    embed.add_field(name="Crime", value=result['crime'], inline=False)
                    embed.add_field(name="Penalty", value=f"🪙 {result['penalty']}", inline=False)
                    embed.add_field(name="New Balance", value=f"🪙 {self.economy.get_balance(ctx.author.id)}", inline=False)
                await ctx.send(embed=embed)
            else:
                await ctx.send("❌ You're too tired to commit crimes right now. Wait 2 hours.")
        
        @self.bot.command(name='jobs')
        async def jobs_cmd(ctx):
            """View available jobs"""
            embed = discord.Embed(title="💼 Available Jobs", color=0x5865f2)
            for job_id, job in self.economy.jobs.items():
                embed.add_field(
                    name=job['name'],
                    value=f"Salary: 🪙 {job['salary']}/hr\nCooldown: {job['cooldown']//60}m",
                    inline=True
                )
            embed.set_footer(text="Use !work <job> to start working!")
            await ctx.send(embed=embed)
        
        # ========== MEDIA & FUN COMMANDS ==========
        @self.bot.command(name='meme')
        async def meme_cmd(ctx, top_text: str = "", *, bottom_text: str = ""):
            """Create a meme (reply to an image)"""
            if not ctx.message.reference:
                await ctx.send("❌ Please reply to an image message to create a meme!")
                return
            
            try:
                referenced_msg = await ctx.channel.fetch_message(ctx.message.reference.message_id)
                if not referenced_msg.attachments:
                    await ctx.send("❌ The replied message doesn't contain an image!")
                    return
                
                image_url = referenced_msg.attachments[0].url
                meme_image = await self.media_processor.create_meme(image_url, top_text, bottom_text)
                
                if meme_image:
                    file = discord.File(meme_image, filename="meme.png")
                    embed = discord.Embed(title="😂 Your Meme", color=0x5865f2)
                    embed.set_image(url="attachment://meme.png")
                    await ctx.send(embed=embed, file=file)
                else:
                    await ctx.send("❌ Failed to create meme. Please try another image.")
                    
            except Exception as e:
                await ctx.send(f"❌ Error creating meme: {e}")
        
        @self.bot.command(name='ascii')
        async def ascii_cmd(ctx, *, text):
            """Convert text to ASCII art"""
            if len(text) > 20:
                await ctx.send("❌ Text too long! Maximum 20 characters.")
                return
            
            ascii_art = pyfiglet.figlet_format(text)
            await ctx.send(f"```{ascii_art}```")
        
        @self.bot.command(name='fact')
        async def fact_cmd(ctx):
            """Get a random interesting fact"""
            fact = await self.web_utils.get_random_fact()
            embed = discord.Embed(title="📚 Did You Know?", description=fact, color=0x5865f2)
            await ctx.send(embed=embed)
        
        @self.bot.command(name='joke')
        async def joke_cmd(ctx):
            """Get a random joke"""
            joke = await self.web_utils.get_joke()
            embed = discord.Embed(title="😂 Joke Time", description=joke, color=0xffd700)
            await ctx.send(embed=embed)
        
        @self.bot.command(name='weather')
        async def weather_cmd(ctx, *, city: str):
            """Get weather for a city"""
            weather = await self.web_utils.get_weather(city)
            if weather:
                embed = discord.Embed(title=f"🌤️ Weather in {weather['city']}", color=0x87ceeb)
                embed.add_field(name="Temperature", value=f"{weather['temperature']}°C", inline=True)
                embed.add_field(name="Conditions", value=weather['description'], inline=True)
                embed.add_field(name="Humidity", value=f"{weather['humidity']}%", inline=True)
                embed.add_field(name="Wind Speed", value=f"{weather['wind_speed']} km/h", inline=True)
                await ctx.send(embed=embed)
            else:
                await ctx.send("❌ Could not fetch weather data. Please check the city name.")
        
        # ========== UTILITY COMMANDS ==========
        @self.bot.command(name='userstats')
        async def userstats_cmd(ctx, member: discord.Member = None):
            """View user statistics"""
            member = member or ctx.author
            stats = self.user_activity[member.id]
            embed = discord.Embed(title=f"📊 Stats for {member}", color=member.color)
            embed.add_field(name="Messages Sent", value=stats['messages'], inline=True)
            embed.add_field(name="Last Active", value=stats['last_active'].strftime("%Y-%m-%d %H:%M") if stats['last_active'] else "Never", inline=True)
            embed.set_thumbnail(url=member.avatar.url if member.avatar else member.default_avatar.url)
            await ctx.send(embed=embed)
        
        @self.bot.command(name='serverstats')
        async def serverstats_cmd(ctx):
            """View server statistics"""
            guild = ctx.guild
            embed = discord.Embed(title=f"📊 {guild.name} Statistics", color=0x5865f2)
            
            # Basic stats
            embed.add_field(name="Members", value=guild.member_count, inline=True)
            embed.add_field(name="Channels", value=len(guild.channels), inline=True)
            embed.add_field(name="Roles", value=len(guild.roles), inline=True)
            
            # Bot stats
            embed.add_field(name="Uptime", value=self.get_uptime(), inline=True)
            embed.add_field(name="Commands Executed", value=self.web_dashboard.stats['commands_executed'], inline=True)
            embed.add_field(name="Messages Processed", value=self.web_dashboard.stats['messages_processed'], inline=True)
            
            # System stats
            cpu_usage = psutil.cpu_percent()
            memory = psutil.virtual_memory()
            embed.add_field(name="CPU Usage", value=f"{cpu_usage}%", inline=True)
            embed.add_field(name="Memory Usage", value=f"{memory.percent}%", inline=True)
            
            await ctx.send(embed=embed)

        # ========== EXISTING ECONOMY COMMANDS ==========
        @self.bot.command(name='balance')
        @commands.check(lambda ctx: not self.whitelist_commands.get('balance', False) or ctx.author.id in self.whitelist)
        async def balance(ctx, member: discord.Member = None):
            """Check your coin balance"""
            member = member or ctx.author
            balance = self.economy.get_balance(member.id)
            embed = discord.Embed(title="💰 Balance", color=0xffd700)
            embed.add_field(name="User", value=member.mention, inline=False)
            embed.add_field(name="Coins", value=f"🪙 {balance}", inline=False)
            
            # Add rank if in top 10
            leaderboard = self.economy.get_leaderboard(10)
            if leaderboard:
                for rank, (user_id, user_balance) in enumerate(leaderboard, 1):
                    if user_id == member.id:
                        embed.add_field(name="Rank", value=f"#{rank} on leaderboard", inline=False)
                        break
            
            await ctx.send(embed=embed)
            self.web_dashboard.log_command('balance')

        @self.bot.command(name='daily')
        @commands.check(lambda ctx: not self.whitelist_commands.get('daily', False) or ctx.author.id in self.whitelist)
        async def daily(ctx):
            """Claim your daily coins"""
            reward = self.economy.claim_daily(ctx.author.id)
            if reward:
                embed = discord.Embed(title="🎁 Daily Reward Claimed!", color=0x57f287)
                embed.add_field(name="Reward", value=f"🪙 +{reward} coins", inline=False)
                embed.add_field(name="New Balance", value=f"🪙 {self.economy.get_balance(ctx.author.id)}", inline=False)
                await ctx.send(embed=embed)
            else:
                last_claim = self.economy.daily_cooldowns.get(ctx.author.id)
                if last_claim:
                    next_claim = last_claim + timedelta(days=1)
                    wait_time = next_claim - datetime.now()
                    hours = int(wait_time.total_seconds() // 3600)
                    minutes = int((wait_time.total_seconds() % 3600) // 60)
                    await ctx.send(f"❌ You can claim your daily reward in {hours}h {minutes}m")
                else:
                    await ctx.send("❌ Error claiming daily reward.")
            
            self.web_dashboard.log_command('daily')

        @self.bot.command(name='leaderboard')
        @commands.check(lambda ctx: not self.whitelist_commands.get('leaderboard', False) or ctx.author.id in self.whitelist)
        async def leaderboard(ctx):
            """View economy leaderboard"""
            leaderboard = self.economy.get_leaderboard(10)
            embed = discord.Embed(title="🏆 Economy Leaderboard", color=0xffd700)
            
            if not leaderboard:
                embed.description = "No users on the leaderboard yet!"
            else:
                for rank, (user_id, balance) in enumerate(leaderboard, 1):
                    user = self.bot.get_user(user_id)
                    username = user.name if user else f"Unknown User ({user_id})"
                    medal = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else f"{rank}."
                    embed.add_field(
                        name=f"{medal} {username}",
                        value=f"🪙 {balance} coins",
                        inline=False
                    )
            
            await ctx.send(embed=embed)
            self.web_dashboard.log_command('leaderboard')

        @self.bot.command(name='shop')
        @commands.check(lambda ctx: not self.whitelist_commands.get('shop', False) or ctx.author.id in self.whitelist)
        async def shop(ctx):
            """View available shop items"""
            embed = discord.Embed(title="🛍️ Shop", color=0x5865f2)
            
            for item_id, item in self.economy.shop_items.items():
                embed.add_field(
                    name=f"{item['name']} - 🪙 {item['price']}",
                    value=item['description'],
                    inline=False
                )
            
            embed.set_footer(text=f"Use {PREFIX}buy <item> to purchase an item")
            await ctx.send(embed=embed)
            self.web_dashboard.log_command('shop')

        @self.bot.command(name='buy')
        @commands.check(lambda ctx: not self.whitelist_commands.get('buy', False) or ctx.author.id in self.whitelist)
        async def buy(ctx, item: str):
            """Purchase an item from the shop"""
            item = item.lower()
            if item not in self.economy.shop_items:
                await ctx.send(f"❌ Item '{item}' not found in shop. Use `{PREFIX}shop` to see available items.")
                return
            
            item_data = self.economy.shop_items[item]
            if self.economy.remove_money(ctx.author.id, item_data['price']):
                # Handle item purchase
                if item == 'color_role':
                    await ctx.send(f"✅ Purchased {item_data['name']}! Contact an admin to set up your custom color role.")
                elif item == 'nickname_change':
                    await ctx.send(f"✅ Purchased {item_data['name']}! You can now change your nickname once.")
                else:
                    await ctx.send(f"✅ Purchased {item_data['name']}!")
                
                # Add to inventory
                self.economy.user_inventory[ctx.author.id][item] = self.economy.user_inventory[ctx.author.id].get(item, 0) + 1
            else:
                await ctx.send(f"❌ You don't have enough coins! You need 🪙 {item_data['price']} but only have 🪙 {self.economy.get_balance(ctx.author.id)}")
            
            self.web_dashboard.log_command('buy')

        # ========== EXISTING MODERATION COMMANDS ==========
        @self.bot.command(name='kick')
        @commands.check(lambda ctx: self.whitelist_commands.get('kick', True) and ctx.author.id in self.whitelist)
        @commands.has_permissions(kick_members=True)
        async def kick(ctx, member: discord.Member, *, reason="No reason provided"):
            """Kick a member from the server"""
            try:
                await member.kick(reason=reason)
                embed = discord.Embed(title="✅ Member Kicked", color=0xf04747, timestamp=datetime.utcnow())
                embed.add_field(name="User", value=f"{member.mention} ({member.id})", inline=False)
                embed.add_field(name="Moderator", value=ctx.author.mention, inline=False)
                embed.add_field(name="Reason", value=reason, inline=False)
                await ctx.send(embed=embed)
                await self.log_mod_action(ctx.guild, f"🦵 {member} was kicked by {ctx.author}", reason)
            except Exception as e:
                await ctx.send(f"❌ Error: {e}")
            self.web_dashboard.log_command('kick')

        # ... (Include all existing moderation commands from your original bot_core.py)

        # ========== EXISTING UTILITY COMMANDS ==========
        @self.bot.command(name='ping')
        @commands.check(lambda ctx: not self.whitelist_commands.get('ping', False) or ctx.author.id in self.whitelist)
        async def ping(ctx):
            """Check bot latency"""
            latency = round(self.bot.latency * 1000)
            embed = discord.Embed(title="🏓 Pong!", color=0x5865f2)
            embed.add_field(name="Latency", value=f"{latency}ms", inline=True)
            embed.add_field(name="API", value="✅ Online", inline=True)
            await ctx.send(embed=embed)
            self.web_dashboard.log_command('ping')

        # ... (Include all existing utility commands from your original bot_core.py)

    # ========== HELPER METHODS ==========
    def parse_duration(self, duration: str) -> Optional[int]:
        """Parse duration string to seconds"""
        try:
            if duration.endswith('s'):
                return int(duration[:-1])
            elif duration.endswith('m'):
                return int(duration[:-1]) * 60
            elif duration.endswith('h'):
                return int(duration[:-1]) * 3600
            elif duration.endswith('d'):
                return int(duration[:-1]) * 86400
            else:
                return int(duration) * 60  # Default to minutes
        except:
            return None

    async def get_or_create_muted_role(self, guild):
        """Get or create muted role"""
        muted_role = discord.utils.get(guild.roles, name="Muted")
        if not muted_role:
            muted_role = await guild.create_role(name="Muted")
            # Set permissions for all channels
            for channel in guild.channels:
                await channel.set_permissions(muted_role, send_messages=False, speak=False)
        return muted_role

    async def log_mod_action(self, guild, action, reason=None):
        """Log moderation actions"""
        try:
            channel = discord.utils.get(guild.channels, name=MOD_LOG_CHANNEL)
            if channel:
                embed = discord.Embed(title="📝 Moderation Log", color=0xfaa61a, timestamp=datetime.utcnow())
                embed.add_field(name="Action", value=action, inline=False)
                if reason:
                    embed.add_field(name="Reason", value=reason, inline=False)
                await channel.send(embed=embed)
        except:
            pass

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

    # ========== EVENT HANDLERS ==========
    def setup_events(self):
        @self.bot.event
        async def on_ready():
            logger.info(f"✅ Bot is online as {self.bot.user}")
            logger.info(f"🎯 Command prefix: {PREFIX} (auto-hidden)")
            logger.info(f"🔒 Whitelist system active: {len(self.whitelist)} authorized users")
            logger.info(f"📚 Loaded {len(self.bot.commands)} commands")
            logger.info("🚀 Bot is ready with ENHANCED FEATURES!")
            self.connection_status.emit(True)
            
            # Auto-connect to Roblox if cookie is available
            await self.auto_connect_roblox()
            
            if self.bot.guilds:
                guild = self.bot.guilds[0]
                logger.info(f"Connected to server: {guild.name}")
                
                # Load channels
                channels = [channel.name for channel in guild.channels 
                           if isinstance(channel, discord.TextChannel)]
                logger.info(f"Found {len(channels)} text channels")
                self.update_server_channels.emit(channels)
                
                # Load members
                self.server_members = [member for member in guild.members 
                                     if not member.bot and member != self.bot.user]
                member_names = [member.name for member in self.server_members]
                logger.info(f"Found {len(member_names)} members")
                self.update_server_members.emit(member_names)
                
                # Load server emojis
                self.server_emojis = [{
                    'name': emoji.name,
                    'id': emoji.id,
                    'animated': emoji.animated,
                    'url': str(emoji.url)
                } for emoji in guild.emojis]
                self.server_emojis_updated.emit(self.server_emojis)
                
                # Load existing DMs and their message history
                await self.load_dm_channels()
                
                # Load recent message history for all channels
                await self.load_channel_history()

        @self.bot.event
        async def on_message(message):
            if message.author == self.bot.user:
                return

            # Log message processing
            self.web_dashboard.log_message()

            # Track user activity
            self.user_activity[message.author.id]['messages'] += 1
            self.user_activity[message.author.id]['last_active'] = datetime.now()

            # Debug logging for commands
            if message.content.startswith((PREFIX, PREFIX.lower(), PREFIX.capitalize())):
                logger.info(f"🎯 Command from {message.author}: {message.content}")

            # Store message in history
            if isinstance(message.channel, discord.DMChannel):
                server_name = "DM"
                channel_name = str(message.author)
                await self.store_dm_message(message.author.name, message.content, "incoming")
                
                # 🔔 TERMINAL DM NOTIFICATION
                print(f"\n{'='*60}")
                print(f"📩 NEW DM FROM: {message.author}")
                print(f"💬 MESSAGE: {message.content}")
                print(f"🕒 TIME: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                print(f"{'='*60}\n")
                
            else:
                server_name = message.guild.name if message.guild else "Unknown Server"
                channel_name = message.channel.name
                await self.store_channel_message(channel_name, message.author.name, message.content, server_name)
                
                # 🔔 TERMINAL CHANNEL MESSAGE NOTIFICATION
                print(f"💬 #{message.channel.name} | {message.author}: {message.content}")
            
            # Convert emojis and emit signal
            content = await self.convert_emoji_shortcodes(message.content, message.guild)
            self.new_message.emit(content, message.author.name, channel_name, server_name)
            
            # Process commands
            await self.bot.process_commands(message)

        @self.bot.event
        async def on_member_join(member):
            """Welcome new members"""
            if self.welcome_enabled:
                try:
                    channel = discord.utils.get(member.guild.channels, name=WELCOME_CHANNEL)
                    if channel:
                        embed = discord.Embed(
                            title=f"👋 Welcome {member.name}!",
                            description=f"Welcome to **{member.guild.name}**!",
                            color=0x57f287,
                            timestamp=datetime.utcnow()
                        )
                        embed.add_field(name="Member Count", value=member.guild.member_count, inline=True)
                        embed.set_thumbnail(url=member.avatar.url if member.avatar else member.default_avatar.url)
                        await channel.send(embed=embed)
                except Exception as e:
                    logger.error(f"Welcome message error: {e}")

        @self.bot.event
        async def on_command_error(ctx, error):
            self.web_dashboard.log_error()
            
            if isinstance(error, commands.CommandNotFound):
                # Don't show error for non-whitelisted users
                return
            elif isinstance(error, commands.CheckFailure):
                # Access control check failed
                command_name = ctx.command.name if ctx.command else "unknown"
                requires_whitelist = self.whitelist_commands.get(command_name, self.whitelist_commands.get('__default__', False))
                
                if requires_whitelist and ctx.author.id not in self.whitelist:
                    embed = discord.Embed(title="🔒 Access Denied", color=0xf04747)
                    embed.description = f"Command `{PREFIX}{command_name}` requires whitelist access.\n\n"
                    embed.description += f"Use `{PREFIX}myid` to get your user ID and send it to the bot owner to request access."
                    await ctx.send(embed=embed)
                else:
                    await ctx.send("❌ You don't have permission to use this command.")
            elif isinstance(error, commands.MissingPermissions):
                await ctx.send("❌ You don't have the required permissions for this command.")
            elif isinstance(error, commands.BotMissingPermissions):
                await ctx.send("❌ I don't have permission to execute that command.")
            elif isinstance(error, commands.MissingRequiredArgument):
                await ctx.send(f"❌ Missing required argument. Use `{PREFIX}help {ctx.command}` for usage.")
            elif isinstance(error, commands.BadArgument):
                await ctx.send(f"❌ Invalid argument provided. Use `{PREFIX}help {ctx.command}` for correct usage.")
            elif isinstance(error, AttributeError):
                # Handle attribute errors gracefully
                logger.error(f"Attribute error in command {ctx.command}: {error}")
                await ctx.send("❌ An internal error occurred. Please try again later.")
            elif isinstance(error, commands.CommandOnCooldown):
                await ctx.send(f"❌ This command is on cooldown. Try again in {error.retry_after:.1f} seconds.")
            else:
                logger.error(f"Unexpected command error in {ctx.command}: {error}")
                # Don't send detailed error messages to users to avoid revealing sensitive information
                await ctx.send("❌ An unexpected error occurred. Please try again later.")

    # ========== MESSAGE HISTORY METHODS ==========
    async def store_channel_message(self, channel_name, author, content, server):
        if channel_name not in self.message_history:
            self.message_history[channel_name] = []
        self.message_history[channel_name].append((author, content, server))
        if len(self.message_history[channel_name]) > 1000:
            self.message_history[channel_name] = self.message_history[channel_name][-1000:]

    async def store_dm_message(self, username, content, direction="incoming"):
        if username not in self.dm_history:
            self.dm_history[username] = []
        self.dm_history[username].append((username if direction == "outgoing" else "You", content, direction))
        if len(self.dm_history[username]) > 1000:
            self.dm_history[username] = self.dm_history[username][-1000:]

    async def load_channel_history(self):
        try:
            if not self.bot.guilds:
                return
            guild = self.bot.guilds[0]
            logger.info("📖 Loading channel message history...")
            for channel in guild.channels:
                if isinstance(channel, discord.TextChannel):
                    try:
                        async for message in channel.history(limit=100):
                            if message.author != self.bot.user:
                                await self.store_channel_message(
                                    channel.name, 
                                    message.author.name, 
                                    message.content,
                                    guild.name
                                )
                    except Exception as e:
                        logger.error(f"Error loading history for {channel.name}: {e}")
            logger.info(f"✅ Loaded message history for {len(self.message_history)} channels")
        except Exception as e:
            logger.error(f"Error loading channel history: {e}")

    async def load_dm_channels(self):
        dm_channels = []
        for channel in self.bot.private_channels:
            if isinstance(channel, discord.DMChannel):
                dm_channels.append(channel.recipient.name)
                await self.load_dm_history(channel)
        self.update_dm_channels.emit(dm_channels)

    async def load_dm_history(self, dm_channel):
        try:
            username = dm_channel.recipient.name
            async for message in dm_channel.history(limit=100):
                if message.author != self.bot.user:
                    direction = "outgoing" if message.author == self.bot.user else "incoming"
                    await self.store_dm_message(username, message.content, direction)
        except Exception as e:
            logger.error(f"Error loading DM history: {e}")

    # ========== EMOJI METHODS ==========
    async def convert_emoji_shortcodes(self, content, guild):
        if guild:
            for emoji in guild.emojis:
                if f":{emoji.name}:" in content:
                    content = content.replace(f":{emoji.name}:", f"<{'a' if emoji.animated else ''}:{emoji.name}:{emoji.id}>")
        return content

    async def convert_emoji_to_discord(self, content, guild):
        if guild:
            for emoji in guild.emojis:
                display_format = f"<{'a' if emoji.animated else ''}:{emoji.name}:{emoji.id}>"
                if display_format in content:
                    content = content.replace(display_format, f"<{'a' if emoji.animated else ''}:{emoji.name}:{emoji.id}>")
        return content

    # ========== BOT CONTROL METHODS ==========
    async def start_bot(self, token):
        try:
            logger.info(f"🚀 Starting bot with {PREFIX} prefix (auto-hidden)...")
            await self.bot.start(token)
        except Exception as e:
            logger.error(f"Bot error: {e}")
            self.connection_status.emit(False)

    def get_loop(self):
        return self.bot_loop

    def run_async(self, coroutine):
        if self.bot_loop and self.bot_loop.is_running():
            return asyncio.run_coroutine_threadsafe(coroutine, self.bot_loop)
        else:
            logger.warning("Bot loop not running")
            return None

    # ========== DISCORD MESSAGING ==========
    async def send_message(self, channel_name, content, embed_data=None, reply_to=None):
        try:
            if not self.bot.guilds:
                return False
            guild = self.bot.guilds[0]
            channel = discord.utils.get(guild.channels, name=channel_name)
            if not channel:
                return False

            content = await self.convert_emoji_to_discord(content, guild)
            
            if embed_data:
                embed = discord.Embed(
                    title=embed_data.get('title'),
                    description=embed_data.get('description'),
                    color=embed_data.get('color', 0x5865f2)
                )
                if embed_data.get('fields'):
                    for field in embed_data['fields']:
                        embed.add_field(
                            name=field['name'],
                            value=field['value'],
                            inline=field.get('inline', False)
                        )
                await channel.send(content, embed=embed)
            else:
                await channel.send(content)
            
            await self.store_channel_message(channel_name, "You", content, guild.name)
            return True
            
        except Exception as e:
            logger.error(f"Send error: {e}")
            return False

    async def create_dm(self, username):
        try:
            if not self.bot.guilds:
                return False
            guild = self.bot.guilds[0]
            user = discord.utils.get(guild.members, name=username)
            if user:
                for dm_channel in self.bot.private_channels:
                    if (isinstance(dm_channel, discord.DMChannel) and 
                        dm_channel.recipient.name == username):
                        self.dm_created.emit(username)
                        return True
                dm_channel = await user.create_dm()
                self.dm_created.emit(username)
                await self.load_dm_channels()
                return True
            return False
        except Exception as e:
            logger.error(f"DM error: {e}")
            return False

    async def send_dm(self, username, content, embed_data=None):
        try:
            for dm_channel in self.bot.private_channels:
                if (isinstance(dm_channel, discord.DMChannel) and 
                    dm_channel.recipient.name == username):
                    
                    if self.bot.guilds:
                        content = await self.convert_emoji_to_discord(content, self.bot.guilds[0])
                    
                    if embed_data:
                        embed = discord.Embed(
                            title=embed_data.get('title'),
                            description=embed_data.get('description'),
                            color=embed_data.get('color', 0x5865f2)
                        )
                        if embed_data.get('fields'):
                            for field in embed_data['fields']:
                                embed.add_field(
                                    name=field['name'],
                                    value=field['value'],
                                    inline=field.get('inline', False)
                                )
                        await dm_channel.send(content, embed=embed)
                    else:
                        await dm_channel.send(content)
                    
                    await self.store_dm_message(username, content, "outgoing")
                    return True
            return False
        except Exception as e:
            logger.error(f"DM send error: {e}")
            return False

    # ========== ROBOX METHODS ==========
    async def auto_connect_roblox(self):
        try:
            from config import ROBLOX_COOKIE
            roblox_cookie = ROBLOX_COOKIE
            if roblox_cookie and roblox_cookie != "your_roblox_cookie_here":
                logger.info("🤖 Auto-connecting to Roblox...")
                self.setup_roblox_client(roblox_cookie)
                if self.roblox_client:
                    success = await self.roblox_client.authenticate()
                    if success:
                        self.roblox_connected.emit(True, f"Auto-connected as {self.roblox_client.username}")
                        self.roblox_status.emit(f"Auto-connected as {self.roblox_client.username}")
                        friends = await self.roblox_client.get_friends()
                        self.roblox_friends_updated.emit(friends)
                        logger.info("✅ Roblox auto-login successful!")
                    else:
                        self.roblox_connected.emit(False, "Auto-connect failed")
                        self.roblox_status.emit("Auto-connect failed")
                        logger.error("❌ Roblox auto-login failed")
            else:
                logger.info("ℹ️ No Roblox cookie found for auto-login")
        except Exception as e:
            logger.error(f"Roblox auto-connect error: {e}")

    def setup_roblox_client(self, roblosecurity_cookie):
        self.roblox_client = RobloxClient(roblosecurity_cookie)
        self.roblox_status.emit("Initializing Roblox connection...")

    async def connect_roblox(self):
        if self.roblox_client:
            success = await self.roblox_client.authenticate()
            if success:
                self.roblox_connected.emit(True, f"Connected as {self.roblox_client.username}")
                self.roblox_status.emit(f"Connected as {self.roblox_client.username}")
                friends = await self.roblox_client.get_friends()
                self.roblox_friends_updated.emit(friends)
                return True
            else:
                self.roblox_connected.emit(False, "Failed to connect to Roblox")
                self.roblox_status.emit("Failed to connect to Roblox")
                return False
        else:
            self.roblox_status.emit("Roblox client not initialized")
            return False

    async def send_roblox_message(self, target_username, message):
        if self.roblox_client and await self.roblox_client.is_authenticated():
            success = await self.roblox_client.send_message_to_username(target_username, message)
            if success:
                self.roblox_message_sent.emit(target_username, message)
                self.roblox_status.emit(f"Message sent to {target_username}")
                return True
            else:
                self.roblox_status.emit(f"Failed to send message to {target_username}")
                return False
        else:
            self.roblox_status.emit("Roblox client not connected")
            return False

    async def get_roblox_friends(self):
        if self.roblox_client and await self.roblox_client.is_authenticated():
            friends = await self.roblox_client.get_friends()
            self.roblox_friends_updated.emit(friends)
            return friends
        return []

    async def stop_bot(self):
        try:
            if self.roblox_client:
                await self.roblox_client.close_session()
        except Exception as e:
            logger.error(f"Error closing Roblox session: {e}")
        await self.bot.close()

    # ========== WEB DASHBOARD ACCESS ==========
    def get_dashboard_stats(self):
        """Get dashboard statistics for external access"""
        return self.web_dashboard.get_stats()

    # ========== AUTO-UPDATE FEATURE ==========
    def check_for_updates(self):
        """Check if script files have been modified (basic auto-update detection)"""
        try:
            current_time = time.time()
            script_files = ['bot_core.py', 'gui.py', 'config.py']
            
            for script_file in script_files:
                if os.path.exists(script_file):
                    mod_time = os.path.getmtime(script_file)
                    if current_time - mod_time < 10:  # File modified in last 10 seconds
                        logger.info(f"🔄 Script file {script_file} was recently modified")
                        return True
            return False
        except Exception as e:
            logger.error(f"Error checking for updates: {e}")
            return False