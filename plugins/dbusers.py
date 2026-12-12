# Join Our Telegram Channel :- @SSBotsUpdates
# Subscribe YouTube Channel For More Bots Updates :- SunilWebTricks
# Ask Doubt Contact Me On telegram @Sunil_Sharma_2_0_Bot

import logging
import motor.motor_asyncio
from config import DB_NAME, DB_URI, LOG_CHANNEL, SHORTLINK_API, SHORTLINK_URL, AUTO_DELETE

logger = logging.getLogger(__name__)

class Database:
    def __init__(self, uri: str, database_name: str):
        self.uri = uri
        self.database_name = database_name
        self.is_connected = False
        self._client = None
        self.db = None
        self.col = None
        self.user_settings = None
        self.bot_settings = None
        self._init_memory_fallback()

        if uri:
            try:
                self._client = motor.motor_asyncio.AsyncIOMotorClient(uri)
                self.db = self._client[database_name]
                self.col = self.db.users
                self.user_settings = self.db.user_settings
                self.bot_settings = self.db.bot_settings
                self.is_connected = True
            except Exception as e:
                logger.error(f"Failed to connect to MongoDB: {e}")
                self._init_memory_fallback()
        else:
            logger.warning("DB_URI is empty. Operating in memory-fallback mode.")

    def _init_memory_fallback(self):
        self._users_memory = {}
        self._settings_memory = {}
        self._bot_settings_memory = {
            "shortener_mode": False,
            "deals_mode": False,
            "shortener_url": SHORTLINK_URL or "",
            "shortener_api": SHORTLINK_API or "",
            "deals_channel": "@Tg_Shoping",
            "deals_channel_link": "https://t.me/Tg_Shoping",
            "fsub_channel": "-1002818525384",
            "fsub_channel_link": "https://t.me/SSBotsUpdates",
            "log_channel": LOG_CHANNEL or -1002818525384,
            "auto_delete": AUTO_DELETE or 30,
        }
        self.is_connected = False

    async def add_user(self, id: int, name: str):
        if self.is_connected and self.col is not None:
            user = {"id": int(id), "name": name}
            await self.col.update_one({"id": int(id)}, {"$set": user}, upsert=True)
        else:
            self._users_memory[int(id)] = {"id": int(id), "name": name}

    async def is_user_exist(self, id: int) -> bool:
        if self.is_connected and self.col is not None:
            user = await self.col.find_one({"id": int(id)})
            return bool(user)
        return int(id) in self._users_memory

    async def total_users_count(self) -> int:
        if self.is_connected and self.col is not None:
            return await self.col.count_documents({})
        return len(self._users_memory)

    async def get_all_users(self):
        if self.is_connected and self.col is not None:
            cursor = self.col.find({})
            async for doc in cursor:
                yield doc
        else:
            for u in self._users_memory.values():
                yield u

    async def delete_user(self, user_id: int):
        if self.is_connected and self.col is not None:
            await self.col.delete_many({"id": int(user_id)})
        else:
            self._users_memory.pop(int(user_id), None)

    # --- User Shortener API & Domain Settings ---
    async def get_user_settings(self, user_id: int) -> dict:
        uid = int(user_id)
        if self.is_connected and self.user_settings is not None:
            data = await self.user_settings.find_one({"user_id": uid})
            if not data:
                data = {"user_id": uid, "shortener_api": None, "base_site": None}
                await self.user_settings.insert_one(data)
            return data
        else:
            if uid not in self._settings_memory:
                self._settings_memory[uid] = {"user_id": uid, "shortener_api": None, "base_site": None}
            return self._settings_memory[uid]

    async def update_user_settings(self, user_id: int, updates: dict):
        uid = int(user_id)
        if self.is_connected and self.user_settings is not None:
            await self.user_settings.update_one({"user_id": uid}, {"$set": updates}, upsert=True)
        else:
            if uid not in self._settings_memory:
                self._settings_memory[uid] = {"user_id": uid, "shortener_api": None, "base_site": None}
            self._settings_memory[uid].update(updates)

    # --- Global Bot Dynamic Settings & Feature Controls ---
    async def get_bot_settings(self) -> dict:
        default_settings = {
            "shortener_mode": False,
            "deals_mode": False,
            "shortener_url": SHORTLINK_URL or "",
            "shortener_api": SHORTLINK_API or "",
            "deals_channel": "@Tg_Shoping",
            "deals_channel_link": "https://t.me/Tg_Shoping",
            "fsub_channel": "-1002818525384",
            "fsub_channel_link": "https://t.me/SSBotsUpdates",
            "log_channel": LOG_CHANNEL or -1002818525384,
            "auto_delete": AUTO_DELETE or 30,
        }
        if self.is_connected and self.bot_settings is not None:
            try:
                data = await self.bot_settings.find_one({"type": "global_config"})
                if not data:
                    await self.bot_settings.insert_one({"type": "global_config", **default_settings})
                    return default_settings
                for k, v in default_settings.items():
                    if k not in data:
                        data[k] = v
                return data
            except Exception as e:
                logger.error(f"Error fetching bot settings from DB: {e}")
                return getattr(self, "_bot_settings_memory", default_settings)
        else:
            if not hasattr(self, "_bot_settings_memory"):
                self._bot_settings_memory = default_settings.copy()
            return self._bot_settings_memory

    async def update_bot_settings(self, updates: dict):
        if self.is_connected and self.bot_settings is not None:
            try:
                await self.bot_settings.update_one({"type": "global_config"}, {"$set": updates}, upsert=True)
            except Exception as e:
                logger.error(f"Error updating bot settings in DB: {e}")
        if not hasattr(self, "_bot_settings_memory"):
            await self.get_bot_settings()
        self._bot_settings_memory.update(updates)

db = Database(DB_URI, DB_NAME)

# Join Our Telegram Channel :- @SSBotsUpdates
# Subscribe YouTube Channel For More Bots Updates :- SunilWebTricks
# Ask Doubt Contact Me On telegram @Sunil_Sharma_2_0_Bot
