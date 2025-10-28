import asyncio
from PyQt5.QtCore import QThread, pyqtSignal
from bot_core import BotCore

class BotThread(QThread):
    status_update = pyqtSignal(str)
    connected = pyqtSignal(bool)
    bot_ready = pyqtSignal(object)
    
    def __init__(self, token):
        super().__init__()
        self.token = token
        self.bot_core = BotCore()
        self.running = True
        self.loop = None
        
    def run(self):
        try:
            if not self.token or self.token == "your_actual_discord_bot_token_goes_here":
                self.status_update.emit("Invalid token - check .env file")
                return
                
            self.status_update.emit("Starting bot...")
            self.loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self.loop)
            
            self.bot_core.bot_loop = self.loop
            
            self.bot_ready.emit(self.bot_core)
            
            self.loop.run_until_complete(self.bot_core.start_bot(self.token))
        except Exception as e:
            error_msg = str(e)
            if "improper token" in error_msg.lower():
                self.status_update.emit("Invalid Discord bot token - check .env file")
            else:
                self.status_update.emit(f"Bot error: {e}")
            
    def stop(self):
        self.running = False
        try:
            if self.loop and self.loop.is_running():
                future = asyncio.run_coroutine_threadsafe(
                    self.bot_core.stop_bot(), 
                    self.loop
                )
                future.result(timeout=5)
        except:
            pass