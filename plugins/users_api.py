# Join Our Telegram Channel :- @SSBotsUpdates
# Subscribe YouTube Channel For More Bots Updates :- SunilWebTricks
# Ask Doubt Contact Me On telegram @Sunil_Sharma_2_0_Bot

import aiohttp
import logging
from plugins.dbusers import db

logger = logging.getLogger(__name__)

async def get_short_link(user: dict, link: str) -> str:
    api_key = user.get("shortener_api")
    base_site = user.get("base_site")

    if not api_key or not base_site:
        return link

    clean_base = base_site.replace("https://", "").replace("http://", "").strip("/")
    url = f"https://{clean_base}/api"
    params = {
        "api": api_key,
        "url": link
    }

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=10)) as response:
                if response.status == 200:
                    data = await response.json()
                    if isinstance(data, dict):
                        if data.get("status") == "success" or "shortenedUrl" in data:
                            return data.get("shortenedUrl") or data.get("url") or link
                        elif "shortenedUrl" in data:
                            return data["shortenedUrl"]
    except Exception as e:
        logger.error(f"Error fetching short link from {base_site}: {e}")

    return link

async def get_user(user_id: int) -> dict:
    return await db.get_user_settings(user_id)

async def update_user_info(user_id: int, value: dict):
    await db.update_user_settings(user_id, value)

# Join Our Telegram Channel :- @SSBotsUpdates
# Subscribe YouTube Channel For More Bots Updates :- SunilWebTricks
# Ask Doubt Contact Me On telegram @Sunil_Sharma_2_0_Bot
