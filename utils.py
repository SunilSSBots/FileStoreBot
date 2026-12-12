# Join Our Telegram Channel :- @SSBotsUpdates
# Subscribe YouTube Channel For More Bots Updates :- SunilWebTricks
# Ask Doubt Contact Me On telegram @Sunil_Sharma_2_0_Bot

import logging
import random
import string
import re
import pytz
import aiohttp
from datetime import datetime
from config import SHORTLINK_API, SHORTLINK_URL
from shortzy import Shortzy

logger = logging.getLogger(__name__)

# Verification Tokens In-Memory Cache
TOKENS = {}
VERIFIED = {}

# Small-caps & Bold-caps typography mapping (e.g. "Have been Sent to Bot PM" -> "𝐇ᴀᴠᴇ ʙᴇᴇɴ 𝐒ᴇɴᴛ ᴛᴏ 𝐁ᴏᴛ 𝐏𝐌")
SMALL_CAPS_MAP = {
    "a": "ᴀ", "b": "ʙ", "c": "ᴄ", "d": "ᴅ", "e": "ᴇ", "f": "ғ", "g": "ɢ",
    "h": "ʜ", "i": "ɪ", "j": "ᴊ", "k": "ᴋ", "l": "ʟ", "m": "ᴍ", "n": "ɴ",
    "o": "ᴏ", "p": "ᴘ", "q": "ǫ", "r": "ʀ", "s": "s", "t": "ᴛ", "u": "ᴜ",
    "v": "ᴠ", "w": "ᴡ", "x": "x", "y": "ʏ", "z": "ᴢ",
    "A": "𝐀", "B": "𝐁", "C": "𝐂", "D": "𝐃", "E": "𝐄", "F": "𝐅", "G": "𝐆",
    "H": "𝐇", "I": "𝐈", "J": "𝐉", "K": "𝐊", "L": "𝐋", "M": "𝐌", "N": "𝐍",
    "O": "𝐎", "P": "𝐏", "Q": "𝐐", "R": "𝐑", "S": "𝐒", "T": "𝐓", "U": "𝐔",
    "V": "𝐕", "W": "𝐖", "X": "𝐗", "Y": "𝐘", "Z": "𝐙"
}

def to_fancy(text: str) -> str:
    """Converts standard text to Bold-Caps & Small-Caps font (e.g. 𝐇ᴀᴠᴇ ʙᴇᴇɴ 𝐒ᴇɴᴛ ᴛᴏ 𝐁ᴏᴛ 𝐏𝐌) while preserving HTML tags, URLs, and variable placeholders"""
    if not text:
        return ""
    parts = re.split(r"(<[^>]+>|\{[^}]+\}|https?://[^\s<]+|/[a-zA-Z_0-9]+|@[a-zA-Z0-9_]+)", text)
    res = []
    for part in parts:
        if (part.startswith("<") and part.endswith(">")) or \
           (part.startswith("{") and part.endswith("}")) or \
           part.startswith("http") or part.startswith("/") or part.startswith("@"):
            res.append(part)
        else:
            res.append("".join(SMALL_CAPS_MAP.get(c, c) for c in part))
    return "".join(res)

async def get_verify_shorted_link(link: str) -> str:
    from plugins.dbusers import db
    settings = await db.get_bot_settings()
    short_url = settings.get("shortener_url") or SHORTLINK_URL
    short_api = settings.get("shortener_api") or SHORTLINK_API

    if not short_url or not short_api:
        return link

    clean_base = short_url.replace("https://", "").replace("http://", "").strip("/")
    
    if clean_base == "api.shareus.io":
        url = f"https://{clean_base}/easy_api"
        params = {
            "key": short_api,
            "link": link,
        }
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    if response.status == 200:
                        return await response.text()
        except Exception as e:
            logger.error(f"Error getting shareus link: {e}")
            return link
    else:
        try:
            shortzy = Shortzy(api_key=short_api, base_site=clean_base)
            shortened = await shortzy.convert(link)
            return shortened
        except Exception as e:
            logger.error(f"Error converting shortzy link: {e}")
            return link

async def check_token(bot, userid: int, token: str) -> bool:
    uid = int(userid)
    if uid in TOKENS:
        tkn_map = TOKENS[uid]
        if token in tkn_map:
            is_used = tkn_map[token]
            return not is_used
    return False

async def get_token(bot, userid: int, link: str) -> str:
    uid = int(userid)
    token = ''.join(random.choices(string.ascii_letters + string.digits, k=7))
    TOKENS[uid] = {token: False}
    verify_target = f"{link}verify-{uid}-{token}"
    shortened_url = await get_verify_shorted_link(verify_target)
    return str(shortened_url)

async def verify_user(bot, userid: int, token: str):
    uid = int(userid)
    if uid in TOKENS:
        TOKENS[uid][token] = True
    tz = pytz.timezone('Asia/Kolkata')
    today_kolkata = datetime.now(tz).date()
    VERIFIED[uid] = str(today_kolkata)

async def check_verification(bot, userid: int) -> bool:
    uid = int(userid)
    tz = pytz.timezone('Asia/Kolkata')
    today_kolkata = datetime.now(tz).date()
    if uid in VERIFIED:
        exp_str = VERIFIED[uid]
        try:
            exp_date = datetime.strptime(exp_str, "%Y-%m-%d").date()
            return exp_date >= today_kolkata
        except Exception:
            return False
    return False

# Join Our Telegram Channel :- @SSBotsUpdates
# Subscribe YouTube Channel For More Bots Updates :- SunilWebTricks
# Ask Doubt Contact Me On telegram @Sunil_Sharma_2_0_Bot
