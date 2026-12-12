# Join Our Telegram Channel :- @SSBotsUpdates
# Subscribe YouTube Channel For More Bots Updates :- SunilWebTricks
# Ask Doubt Contact Me On telegram @Sunil_Sharma_2_0_Bot

import re
import os
from os import environ
from Script import script

id_pattern = re.compile(r'^-?\d+$')

def is_enabled(value, default=False):
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    val = str(value).strip().lower()
    if val in ["true", "yes", "1", "enable", "y"]:
        return True
    elif val in ["false", "no", "0", "disable", "n"]:
        return False
    return default

# Bot Information
API_ID = int(environ.get("API_ID", "") or 0)
API_HASH = environ.get("API_HASH", "")
BOT_TOKEN = environ.get("BOT_TOKEN", "")
BOT_USERNAME = environ.get("BOT_USERNAME", "SS_File_StoreBot").replace("@", "")

PICS = (environ.get('PICS', 'https://iili.io/oTqkwDG.jpg')).split()
ADMINS = [int(admin) for admin in environ.get('ADMINS', '2032446867').split() if id_pattern.search(admin)]
PORT = int(environ.get("PORT", "3000") or 3000)

# Database Information
DB_URI = environ.get("DB_URI", "")
DB_NAME = environ.get("DB_NAME", "Ssfilestorebot")

# Auto Delete Information
AUTO_DELETE_MODE = is_enabled(environ.get('AUTO_DELETE_MODE', "True"), True)
AUTO_DELETE = int(environ.get("AUTO_DELETE", "30") or 30)  # Time in Minutes
AUTO_DELETE_TIME = int(environ.get("AUTO_DELETE_TIME", "1800") or 1800)  # Time in Seconds

# Storage Channel Information
LOG_CHANNEL = int(environ.get("LOG_CHANNEL", "-1002818525384") or -1002818525384)

# Force Subscribe & Deals Channel Configuration
FSUB_CHANNEL = environ.get("FSUB_CHANNEL", "-1002818525384")
FSUB_CHANNEL_LINK = environ.get("FSUB_CHANNEL_LINK", "https://t.me/SSBotsUpdates")
VERIFY_PIC = environ.get("VERIFY_PIC", "")
FSUB_AUTO_DELETE = int(environ.get("FSUB_AUTO_DELETE", "30") or 30)
OWNER_USERNAME = environ.get("OWNER_USERNAME", "Sunil_Sharma_2_0_Bot").replace("@", "")

DEALS_CHANNEL = environ.get("DEALS_CHANNEL", "@Tg_Shoping")
DEALS_CHANNEL_LINK = environ.get("DEALS_CHANNEL_LINK", "https://t.me/Tg_Shoping")
DEALS_MODE = is_enabled(environ.get('DEALS_MODE', "False"), False)

# File Caption Information
CUSTOM_FILE_CAPTION = environ.get("CUSTOM_FILE_CAPTION", script.CAPTION)

# Public File Store (Allow everyone or only admins)
PUBLIC_FILE_STORE = is_enabled(environ.get('PUBLIC_FILE_STORE', "True"), True)

# Shortlink & Verification Configuration
SHORTENER_MODE = is_enabled(environ.get('SHORTENER_MODE', "False"), False)
SHORTLINK_URL = environ.get("SHORTLINK_URL", "").replace("https://", "").replace("http://", "").strip("/")
SHORTLINK_API = environ.get("SHORTLINK_API", "")
VERIFY_TUTORIAL = environ.get("VERIFY_TUTORIAL", "")

# Keep-Alive Configuration
# Paste your Render URL here once (e.g. "https://your-bot.onrender.com")
# Automatically used by BOTH bot.py self-ping and GitHub Actions (.github/workflows/keep_alive.yml)
DEFAULT_KEEP_ALIVE_URL = ""

KEEP_ALIVE_URL = (
    environ.get("KEEP_ALIVE_URL")
    or environ.get("RENDER_EXTERNAL_URL")
    or environ.get("APP_URL")
    or DEFAULT_KEEP_ALIVE_URL
).strip().rstrip("/")
PING_INTERVAL = int(environ.get("PING_INTERVAL", "600") or 600)  # Seconds (default: 10 min)

# Join Our Telegram Channel :- @SSBotsUpdates
# Subscribe YouTube Channel For More Bots Updates :- SunilWebTricks
# Ask Doubt Contact Me On telegram @Sunil_Sharma_2_0_Bot
