# Join Our Telegram Channel :- @SSBotsUpdates
# Subscribe YouTube Channel For More Bots Updates :- SunilWebTricks
# Ask Doubt Contact Me On telegram @Sunil_Sharma_2_0_Bot

import os
import base64
import logging
from pyrogram import Client, filters
from config import ADMINS, LOG_CHANNEL, PUBLIC_FILE_STORE
from plugins.dbusers import db
from plugins.users_api import get_user, get_short_link

logger = logging.getLogger(__name__)

async def allowed(_, __, message):
    if PUBLIC_FILE_STORE:
        return True
    if message.from_user and message.from_user.id in ADMINS:
        return True
    return False

@Client.on_message((filters.document | filters.video | filters.audio | filters.photo) & filters.private & filters.create(allowed))
async def incoming_gen_link(bot: Client, message):
    username = (await bot.get_me()).username
    settings = await db.get_bot_settings()
    log_ch = int(settings.get("log_channel") or LOG_CHANNEL)
    
    post = await message.copy(log_ch)
    file_id = str(post.id)
    raw_str = f"file_{file_id}"
    outstr = base64.urlsafe_b64encode(raw_str.encode("ascii")).decode().strip("=")
    
    user_id = message.from_user.id
    user = await get_user(user_id)
    share_link = f"https://t.me/{username}?start={outstr}"

    if user.get("base_site") and user.get("shortener_api"):
        short_link = await get_short_link(user, share_link)
        await message.reply(
            f"<blockquote>🔗 <b>Your Shareable Link</b>\n\n"
            f"⚡ <b>Short Link:</b>\n<code>{short_link}</code>\n\n"
            f"🌐 <b>Direct Link:</b>\n<code>{share_link}</code></blockquote>",
            disable_web_page_preview=True
        )
    else:
        await message.reply(
            f"<blockquote>🔗 <b>Your Shareable Link</b>\n\n"
            f"🌐 <b>Direct Link:</b>\n<code>{share_link}</code></blockquote>",
            disable_web_page_preview=True
        )

@Client.on_message(filters.command(['link']) & filters.create(allowed))
async def gen_link_s(bot: Client, message):
    username = (await bot.get_me()).username
    replied = message.reply_to_message
    if not replied:
        return await message.reply('⚠️ <b>Reply to a message, file, or video to generate a shareable link.</b>')
    
    settings = await db.get_bot_settings()
    log_ch = int(settings.get("log_channel") or LOG_CHANNEL)
    
    post = await replied.copy(log_ch)
    file_id = str(post.id)
    raw_str = f"file_{file_id}"
    outstr = base64.urlsafe_b64encode(raw_str.encode("ascii")).decode().strip("=")
    
    user_id = message.from_user.id
    user = await get_user(user_id)
    share_link = f"https://t.me/{username}?start={outstr}"

    if user.get("base_site") and user.get("shortener_api"):
        short_link = await get_short_link(user, share_link)
        await message.reply(
            f"<blockquote>🔗 <b>Your Shareable Link</b>\n\n"
            f"⚡ <b>Short Link:</b>\n<code>{short_link}</code>\n\n"
            f"🌐 <b>Direct Link:</b>\n<code>{share_link}</code></blockquote>",
            disable_web_page_preview=True
        )
    else:
        await message.reply(
            f"<blockquote>🔗 <b>Your Shareable Link</b>\n\n"
            f"🌐 <b>Direct Link:</b>\n<code>{share_link}</code></blockquote>",
            disable_web_page_preview=True
        )

# Join Our Telegram Channel :- @SSBotsUpdates
# Subscribe YouTube Channel For More Bots Updates :- SunilWebTricks
# Ask Doubt Contact Me On telegram @Sunil_Sharma_2_0_Bot
