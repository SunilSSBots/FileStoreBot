# Join Our Telegram Channel :- @SSBotsUpdates
# Subscribe YouTube Channel For More Bots Updates :- SunilWebTricks
# Ask Doubt Contact Me On telegram @Sunil_Sharma_2_0_Bot

import os
import sys
import logging
import logging.config
import asyncio
from datetime import datetime, date
import pytz
from pyrogram import Client, idle
from pyrogram.types import Message
from typing import Union, Optional, AsyncGenerator
import aiohttp
from aiohttp import web
from config import (
    API_ID, 
    API_HASH, 
    BOT_TOKEN, 
    LOG_CHANNEL, 
    PORT,
    BOT_USERNAME,
    KEEP_ALIVE_URL,
    PING_INTERVAL
)
from Script import script

# Logging Setup
if os_path := getattr(logging.config, 'fileConfig', None):
    try:
        logging.config.fileConfig('logging.conf')
    except Exception:
        logging.basicConfig(level=logging.INFO)
logging.getLogger().setLevel(logging.INFO)
logging.getLogger("pyrogram").setLevel(logging.ERROR)

logger = logging.getLogger("SSFileStoreBot")

class FileStoreBot(Client):
    def __init__(self):
        super().__init__(
            name="SSFileStore",
            api_id=API_ID,
            api_hash=API_HASH,
            bot_token=BOT_TOKEN,
            workers=50,
            plugins={"root": "plugins"},
            sleep_threshold=10,
        )

    async def iter_messages(
        self,
        chat_id: Union[int, str],
        limit: int,
        offset: int = 0,
    ) -> Optional[AsyncGenerator[Message, None]]:
        """Iterate through chat messages sequentially in chunks"""
        current = offset
        while True:
            new_diff = min(200, limit - current)
            if new_diff <= 0:
                return
            messages = await self.get_messages(chat_id, list(range(current, current + new_diff + 1)))
            for message in messages:
                yield message
                current += 1

app_bot = FileStoreBot()

# Lightweight Health-Check Web Server for Cloud Run / Render / Koyeb
routes = web.RouteTableDef()

@routes.get("/")
@routes.head("/")
async def root_handler(_):
    return web.json_response({
        "status": "running",
        "service": "SS FileStore Bot",
        "bot": f"@{app_bot.username if hasattr(app_bot, 'username') else BOT_USERNAME}",
        "channel": "@SSBotsUpdates",
        "youtube": "SunilWebTricks",
        "version": "3.0.0"
    })

@routes.get("/health")
@routes.head("/health")
async def health_handler(_):
    return web.json_response({"status": "ok"})

async def keep_alive_pinger():
    """Periodically pings the public service /health URL to keep free Render instances awake."""
    if not KEEP_ALIVE_URL or not KEEP_ALIVE_URL.startswith(("http://", "https://")):
        logger.info("Keep-alive self-ping disabled (no valid KEEP_ALIVE_URL / RENDER_EXTERNAL_URL set).")
        return

    health_url = f"{KEEP_ALIVE_URL}/health"
    interval = max(60, PING_INTERVAL)
    logger.info(f"Keep-alive self-ping enabled for {health_url} every {interval}s")

    timeout = aiohttp.ClientTimeout(total=15)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        while True:
            try:
                await asyncio.sleep(interval)
                async with session.get(health_url) as resp:
                    logger.info(f"Keep-alive ping {health_url} -> HTTP {resp.status}")
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.warning(f"Keep-alive ping failed: {e}")

async def start():
    print("\n" + "="*60)
    print("🚀 Initializing SS FileStore Bot")
    print("# Join Our Telegram Channel :- @SSBotsUpdates")
    print("# Subscribe YouTube Channel For More Bots Updates :- SunilWebTricks")
    print("# Ask Doubt Contact Me On telegram @Sunil_Sharma_2_0_Bot")
    print("="*60 + "\n")

    await app_bot.start()
    bot_info = await app_bot.get_me()
    app_bot.username = bot_info.username
    print(f"✅ Bot Started Successfully as @{bot_info.username}")

    # Start healthcheck HTTP web server on configured PORT
    server_app = web.Application()
    server_app.add_routes(routes)
    runner = web.AppRunner(server_app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()
    print(f"🌐 Health-check server listening on port {PORT}")

    # Start background keep-alive pinger (auto-uses RENDER_EXTERNAL_URL on Render)
    ping_task = asyncio.create_task(keep_alive_pinger())

    # Send restart alert to LOG_CHANNEL
    tz = pytz.timezone('Asia/Kolkata')
    today = date.today()
    now = datetime.now(tz)
    time_str = now.strftime("%I:%M:%S %p")
    # Check if this reboot was triggered by /restart command
    if os.path.exists("restart_msg.txt"):
        try:
            with open("restart_msg.txt", "r") as f:
                content = f.read().strip()
            os.remove("restart_msg.txt")
            if ":" in content:
                chat_id_str, msg_id_str = content.split(":")
                await app_bot.edit_message_text(
                    chat_id=int(chat_id_str),
                    message_id=int(msg_id_str),
                    text="<blockquote>✅ <b>Bot Restarted Successfully</b>\n\n⚡ <i>All systems are online and ready.</i></blockquote>"
                )
        except Exception as e:
            logger.warning(f"Failed to update restart message: {e}")

    print("⚡ SS FileStore Bot is now online and listening for messages.")
    print("# Join Our Telegram Channel :- @SSBotsUpdates")
    print("# Subscribe YouTube Channel For More Bots Updates :- SunilWebTricks")
    print("# Ask Doubt Contact Me On telegram @Sunil_Sharma_2_0_Bot\n")
    try:
        await idle()
    finally:
        ping_task.cancel()
        try:
            await ping_task
        except asyncio.CancelledError:
            pass
        await runner.cleanup()
        await app_bot.stop()

if __name__ == '__main__':
    loop = asyncio.get_event_loop()
    try:
        loop.run_until_complete(start())
    except KeyboardInterrupt:
        logger.info("Service stopped gracefully. Bye 👋")

# Join Our Telegram Channel :- @SSBotsUpdates
# Subscribe YouTube Channel For More Bots Updates :- SunilWebTricks
# Ask Doubt Contact Me On telegram @Sunil_Sharma_2_0_Bot
