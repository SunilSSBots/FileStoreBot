# Join Our Telegram Channel :- @SSBotsUpdates
# Subscribe YouTube Channel For More Bots Updates :- SunilWebTricks
# Ask Doubt Contact Me On telegram @Sunil_Sharma_2_0_Bot

import os
import logging
import random
import asyncio
import base64
import json
from typing import Union, Optional
from validators import domain
from Script import script
from plugins.dbusers import db
from plugins.users_api import get_user, update_user_info
from pyrogram import Client, filters, enums
from pyrogram.errors import UserNotParticipant, FloodWait
from pyrogram.types import (
    InlineKeyboardButton, 
    InlineKeyboardMarkup, 
    Message, 
    CallbackQuery
)
from utils import verify_user, check_token, check_verification, get_token, to_fancy
from config import (
    PICS, 
    ADMINS, 
    LOG_CHANNEL, 
    AUTO_DELETE_MODE, 
    AUTO_DELETE, 
    AUTO_DELETE_TIME, 
    CUSTOM_FILE_CAPTION, 
    VERIFY_TUTORIAL,
    FSUB_CHANNEL,
    FSUB_CHANNEL_LINK,
    VERIFY_PIC,
    FSUB_AUTO_DELETE,
    OWNER_USERNAME,
    DEALS_CHANNEL,
    DEALS_CHANNEL_LINK
)

logger = logging.getLogger(__name__)

def get_size(size):
    """Get file size in human-readable format"""
    units = ["Bytes", "KB", "MB", "GB", "TB", "PB"]
    size = float(size)
    i = 0
    while size >= 1024.0 and i < len(units) - 1:
        i += 1
        size /= 1024.0
    return "%.2f %s" % (size, units[i])

def formate_file_name(file_name):
    """Clean up brackets and advertisement URLs from file names"""
    if not file_name:
        return ""
    for c in ["[", "]", "(", ")"]:
        file_name = file_name.replace(c, "")
    cleaned = ' '.join(
        filter(lambda x: not x.startswith('http') and not x.startswith('@') and not x.startswith('www.'), file_name.split())
    )
    return cleaned.strip()

def parse_channel_id(channel_id_or_user) -> Optional[Union[int, str]]:
    """Normalizes a channel ID (-100...), @username, or public t.me/username URL; returns None if disabled."""
    if channel_id_or_user is None:
        return None
    raw = str(channel_id_or_user).strip()
    if not raw or raw.lower() in ("none", "off", "false", "0"):
        return None
    if raw.startswith("-100") and raw[1:].isdigit():
        return int(raw)
    if raw.lstrip("-").isdigit():
        return int(raw)
    # Normalize public Telegram links like https://t.me/SSBotsUpdates -> @SSBotsUpdates
    for prefix in ("https://t.me/", "http://t.me/", "t.me/", "https://telegram.me/", "http://telegram.me/"):
        if raw.lower().startswith(prefix):
            slug = raw[len(prefix):].strip().split("/")[0].split("?")[0]
            if slug and not slug.startswith("+") and slug.lower() != "joinchat":
                return f"@{slug.lstrip('@')}"
            return None
    return raw if raw.startswith("@") else f"@{raw}"

def is_valid_tg_url(url: Optional[str]) -> bool:
    """Validates that a Telegram channel URL is usable inside an InlineKeyboardButton."""
    if not url or not isinstance(url, str):
        return False
    u = url.strip()
    if not u.startswith(("https://t.me/", "http://t.me/", "https://telegram.me/")):
        return False
    slug = u.split("t.me/", 1)[-1] if "t.me/" in u else u.split("telegram.me/", 1)[-1]
    if not slug or slug.startswith("-"):
        return False
    return True

async def get_invite_link(bot: Client, chat_id: Union[str, int], fallback_link: str = "") -> Optional[str]:
    """Generates a working invite link for private (-100...) or public channels with FloodWait handling."""
    try:
        invite = await bot.create_chat_invite_link(chat_id=chat_id)
        if invite and invite.invite_link:
            return invite.invite_link
    except FloodWait as e:
        logger.warning(f"Sleep of {e.value}s caused by FloodWait while creating invite link...")
        await asyncio.sleep(e.value)
        return await get_invite_link(bot, chat_id, fallback_link)
    except Exception as e:
        logger.warning(f"create_chat_invite_link failed for {chat_id}: {e}")

    # Fallback 1: Export existing primary invite link
    try:
        exported = await bot.export_chat_invite_link(chat_id=chat_id)
        if is_valid_tg_url(exported):
            return exported
    except Exception:
        pass

    # Fallback 2: Fetch public username or invite link from chat info
    try:
        chat = await bot.get_chat(chat_id)
        if getattr(chat, "invite_link", None) and is_valid_tg_url(chat.invite_link):
            return chat.invite_link
        if getattr(chat, "username", None):
            return f"https://t.me/{chat.username}"
    except Exception:
        pass

    # Fallback 3: Configured fallback URL if valid
    if is_valid_tg_url(fallback_link):
        return fallback_link
    if isinstance(chat_id, str) and chat_id.startswith("@"):
        return f"https://t.me/{chat_id.lstrip('@')}"
    return None

async def _auto_delete_fsub_prompt(messages: list, delay: int = 30):
    """Auto-deletes force-sub prompt messages in the background without blocking handlers."""
    if delay <= 0:
        return
    await asyncio.sleep(delay)
    for msg in messages:
        try:
            if msg:
                await msg.delete()
        except Exception:
            pass

async def is_user_joined(
    bot: Client,
    message: Message,
    channel_target,
    fallback_link: str = "",
    retry_url: str = "",
    prompt_text: str = "",
    button_label: str = "📢 Join Our Channel"
) -> bool:
    """Checks channel membership with FloodWait retry, ban check, dynamic invite link, and auto-delete prompt."""
    channel_chat_id = parse_channel_id(channel_target)
    if not channel_chat_id:
        return True

    user_id = message.from_user.id

    # Always allow Bot Admins so misconfigured Force-Sub never locks admins out of /start or /settings
    if user_id in ADMINS:
        return True

    while True:
        try:
            member = await bot.get_chat_member(chat_id=channel_chat_id, user_id=user_id)
            break
        except FloodWait as e:
            logger.warning(f"Sleep of {e.value}s caused by FloodWait in get_chat_member...")
            await asyncio.sleep(e.value)
        except UserNotParticipant:
            member = None
            break
        except Exception as e:
            logger.error(f"Force-sub check error for channel {channel_chat_id} ({type(e).__name__}): {e}")
            await message.reply_text(
                text=(
                    f"<blockquote>⚠️ <b>Unable to verify channel membership right now.</b>\n"
                    f"Please contact Support: <b><a href='https://t.me/{OWNER_USERNAME}'>Click Here</a></b></blockquote>"
                ),
                parse_mode=enums.ParseMode.HTML,
                disable_web_page_preview=True
            )
            return False

    if member is not None:
        if member.status == enums.ChatMemberStatus.BANNED:
            await message.reply_text(
                text=(
                    f"<blockquote>🚫 <b>Access Denied</b>\n\n"
                    f"You are currently banned from our channel and cannot use this bot.\n"
                    f"Contact Admin: <b><a href='https://t.me/{OWNER_USERNAME}'>@{OWNER_USERNAME}</a></b></blockquote>"
                ),
                parse_mode=enums.ParseMode.HTML,
                disable_web_page_preview=True
            )
            return False

        if member.status in (
            enums.ChatMemberStatus.OWNER,
            enums.ChatMemberStatus.ADMINISTRATOR,
            enums.ChatMemberStatus.MEMBER,
            enums.ChatMemberStatus.RESTRICTED,
        ):
            return True

    # User is not a participant (UserNotParticipant or LEFT)
    invite_url = await get_invite_link(bot, channel_chat_id, fallback_link=fallback_link)
    if not invite_url:
        logger.error(f"Could not generate or find a valid invite link for channel {channel_chat_id}")
        await message.reply_text(
            text=(
                f"<blockquote>⚠️ <b>Channel invite link unavailable.</b>\n"
                f"Please contact Support: <b><a href='https://t.me/{OWNER_USERNAME}'>Click Here</a></b></blockquote>"
            ),
            parse_mode=enums.ParseMode.HTML,
            disable_web_page_preview=True
        )
        return False

    buttons = [[InlineKeyboardButton(button_label, url=invite_url)]]
    if retry_url:
        buttons.append([InlineKeyboardButton("🔄 Try Again", url=retry_url)])
    reply_markup = InlineKeyboardMarkup(buttons)

    caption_text = prompt_text or script.FORCE_SUB_TXT.format(message.from_user.mention)

    if VERIFY_PIC:
        try:
            ver = await message.reply_photo(
                photo=VERIFY_PIC,
                caption=caption_text,
                parse_mode=enums.ParseMode.HTML,
                reply_markup=reply_markup,
                protect_content=True
            )
        except Exception as e:
            logger.warning(f"Failed to send VERIFY_PIC photo, falling back to text: {e}")
            ver = await message.reply_text(
                text=caption_text,
                parse_mode=enums.ParseMode.HTML,
                reply_markup=reply_markup,
                disable_web_page_preview=True,
                protect_content=True
            )
    else:
        ver = await message.reply_text(
            text=caption_text,
            parse_mode=enums.ParseMode.HTML,
            reply_markup=reply_markup,
            disable_web_page_preview=True,
            protect_content=True
        )

    asyncio.create_task(_auto_delete_fsub_prompt([ver, message], delay=FSUB_AUTO_DELETE))
    return False

async def schedule_auto_delete(client: Client, chat_id: int, messages_to_delete: list):
    """Asynchronous background worker for silently auto-deleting delivered files without blocking the main event loop"""
    if not AUTO_DELETE_MODE or not messages_to_delete:
        return
    try:
        await asyncio.sleep(AUTO_DELETE_TIME)
        for msg in messages_to_delete:
            try:
                await msg.delete()
            except Exception:
                pass
    except Exception as e:
        logger.error(f"Error in schedule_auto_delete: {e}")

@Client.on_message(filters.command("start") & filters.incoming)
async def start(client: Client, message: Message):
    if not message.from_user:
        return

    user_id = message.from_user.id
    me = await client.get_me()
    username = me.username
    settings = await db.get_bot_settings()

    if not await db.is_user_exist(user_id):
        await db.add_user(user_id, message.from_user.first_name)
        try:
            log_ch = int(settings.get("log_channel") or LOG_CHANNEL)
            await client.send_message(log_ch, script.LOG_TEXT.format(message.from_user.mention, user_id))
        except Exception:
            pass

    # Parameter data (if clicked start=payload)
    has_payload = len(message.command) == 2
    data = message.command[1].strip() if has_payload else ""
    retry_url = f"https://t.me/{username}?start={data}" if data else f"https://t.me/{username}?start"

    # --- 1. Force-Subscribe Check ---
    fsub_target = settings["fsub_channel"] if "fsub_channel" in settings else FSUB_CHANNEL
    raw_fsub_link = settings.get("fsub_channel_link") or FSUB_CHANNEL_LINK
    fsub_link = raw_fsub_link if is_valid_tg_url(raw_fsub_link) else FSUB_CHANNEL_LINK

    if parse_channel_id(fsub_target):
        joined = await is_user_joined(
            bot=client,
            message=message,
            channel_target=fsub_target,
            fallback_link=fsub_link,
            retry_url=retry_url,
            prompt_text=script.FORCE_SUB_TXT.format(message.from_user.mention),
            button_label="📢 Join Updates Channel"
        )
        if not joined:
            return

    # --- 2. Simple /start without parameters ---
    if not has_payload:
        buttons = []
        if is_valid_tg_url(fsub_link):
            buttons.append([InlineKeyboardButton("📢 Official Channel", url=fsub_link)])
        buttons.extend([
            [
                InlineKeyboardButton("💬 Support Group", url="https://t.me/SSBotsChatt"),
                InlineKeyboardButton("📖 Help", callback_data="help")
            ],
            [
                InlineKeyboardButton("ℹ️ About", callback_data="about"),
                InlineKeyboardButton("⚙️ Settings", callback_data="open_settings_user")
            ]
        ])
        reply_markup = InlineKeyboardMarkup(buttons)
        photo = random.choice(PICS) if PICS else "https://ibb.co/M5fpFZVQ"
        await message.reply_photo(
            photo=photo,
            caption=script.START_TXT.format(message.from_user.mention, me.mention),
            reply_markup=reply_markup,
            parse_mode=enums.ParseMode.HTML
        )
        return

    # --- 3. Handle Verification Token Callback ---
    if data.startswith("verify-"):
        parts = data.split("-")
        if len(parts) >= 3:
            userid = parts[1]
            token = parts[2]
            if str(user_id) != str(userid):
                return await message.reply_text("❌ <b>Invalid or expired verification link.</b>", protect_content=True, parse_mode=enums.ParseMode.HTML)

            is_valid = await check_token(client, userid, token)
            if is_valid:
                await message.reply_text(
                    f"<blockquote>✅ <b>Verification Successful</b>\n\n"
                    f"Welcome back, {message.from_user.mention}! You now have unlimited file access for today.</blockquote>",
                    protect_content=True,
                    parse_mode=enums.ParseMode.HTML
                )
                await verify_user(client, userid, token)
            else:
                return await message.reply_text("❌ <b>Invalid or expired verification link.</b>", protect_content=True, parse_mode=enums.ParseMode.HTML)
            return

    # --- 4. Deals Channel Join Verification (If Deals Mode is ON) ---
    if settings.get("deals_mode"):
        deals_target = settings["deals_channel"] if "deals_channel" in settings else DEALS_CHANNEL
        raw_deals_link = settings.get("deals_channel_link") or DEALS_CHANNEL_LINK
        deals_link = raw_deals_link if is_valid_tg_url(raw_deals_link) else DEALS_CHANNEL_LINK
        if parse_channel_id(deals_target):
            joined_deals = await is_user_joined(
                bot=client,
                message=message,
                channel_target=deals_target,
                fallback_link=deals_link,
                retry_url=retry_url,
                prompt_text=script.DEALS_JOIN_TXT.format(message.from_user.mention),
                button_label="🛍️ Join Deals Channel"
            )
            if not joined_deals:
                return

    # --- 5. Shortener Verification (If Shortener Mode is ON) ---
    if settings.get("shortener_mode"):
        is_verified = await check_verification(client, user_id)
        if not is_verified:
            verify_url = await get_token(client, user_id, f"https://t.me/{username}?start=")
            btn = [
                [InlineKeyboardButton("✅ Verify Now", url=verify_url)],
                [InlineKeyboardButton("🔄 Try Again", url=retry_url)]
            ]
            if VERIFY_TUTORIAL:
                btn.insert(1, [InlineKeyboardButton("❓ How To Verify", url=VERIFY_TUTORIAL)])
            return await message.reply_text(
                "<blockquote>🔒 <b>Verification Required</b>\n\n"
                "Complete a quick one-step verification to unlock your file.</blockquote>",
                reply_markup=InlineKeyboardMarkup(btn),
                protect_content=True,
                parse_mode=enums.ParseMode.HTML
            )

    # --- 6. Handle File Delivery ---
    try:
        padded = data + "=" * (-len(data) % 4)
        decoded = base64.urlsafe_b64decode(padded.encode("ascii")).decode("ascii")
        if decoded.startswith("file_"):
            single_id = int(decoded.replace("file_", ""))
        else:
            single_id = int(decoded)

        log_ch = int(settings.get("log_channel") or LOG_CHANNEL)
        msg = await client.get_messages(log_ch, single_id)
        if not msg or msg.empty:
            return await message.reply("❌ <b>File not found or has been removed from storage.</b>", parse_mode=enums.ParseMode.HTML)

        if msg.media:
            media_obj = getattr(msg, msg.media.value, None)
            title = formate_file_name(getattr(media_obj, "file_name", ""))
            size = get_size(getattr(media_obj, "file_size", 0))

            caption = getattr(msg, 'caption', '') or ''
            if hasattr(caption, 'html'):
                caption = caption.html

            if CUSTOM_FILE_CAPTION:
                try:
                    f_caption = CUSTOM_FILE_CAPTION.format(
                        file_name=title,
                        file_size=size,
                        file_caption=caption
                    )
                except Exception:
                    f_caption = caption or title
            else:
                f_caption = caption or title

            del_msg = await msg.copy(chat_id=user_id, caption=f_caption, protect_content=False)
        else:
            del_msg = await msg.copy(chat_id=user_id, protect_content=False)

        if AUTO_DELETE_MODE and del_msg:
            asyncio.create_task(schedule_auto_delete(client, user_id, [del_msg]))

    except Exception as e:
        logger.error(f"Error processing single file request: {e}")
        await message.reply("❌ <b>Invalid or expired file link.</b>", parse_mode=enums.ParseMode.HTML)

@Client.on_message(filters.command('api') & filters.private)
async def shortener_api_handler(client: Client, m: Message):
    if not m.from_user:
        return
    user_id = m.from_user.id
    user = await get_user(user_id)
    cmd = m.command

    if len(cmd) == 1:
        s = script.SHORTENER_API_MESSAGE.format(
            base_site=user.get("base_site") or "None",
            shortener_api=user.get("shortener_api") or "None"
        )
        return await m.reply(s, parse_mode=enums.ParseMode.HTML)

    elif len(cmd) == 2:
        api = cmd[1].strip()
        if api.lower() == "none":
            await update_user_info(user_id, {"shortener_api": None})
            return await m.reply("<blockquote>✅ <b>Shortener API Removed</b>\n\nYour personal shortener API key has been cleared.</blockquote>", parse_mode=enums.ParseMode.HTML)

        await update_user_info(user_id, {"shortener_api": api})
        await m.reply(f"<blockquote>✅ <b>Shortener API Updated</b>\n\n🔑 <b>API Key:</b> <code>{api}</code></blockquote>", parse_mode=enums.ParseMode.HTML)

@Client.on_message(filters.command("base_site") & filters.private)
async def base_site_handler(client: Client, m: Message):
    if not m.from_user:
        return
    user_id = m.from_user.id
    user = await get_user(user_id)
    cmd = m.command

    usage_text = (
        "<blockquote>🌐 <b>Shortener Domain Setup</b>\n\n"
        f"• <b>Current Domain:</b> <code>{user.get('base_site') or 'None'}</code>\n"
        "• <b>Set Domain:</b> <code>/base_site droplink.co</code>\n"
        "• <b>Remove Domain:</b> <code>/base_site None</code></blockquote>"
    )

    if len(cmd) == 1:
        return await m.reply(text=usage_text, disable_web_page_preview=True, parse_mode=enums.ParseMode.HTML)

    elif len(cmd) == 2:
        raw_site = cmd[1].strip()
        if raw_site.lower() == "none":
            await update_user_info(user_id, {"base_site": None})
            return await m.reply("<blockquote>✅ <b>Base Site Removed</b>\n\nYour personal shortener domain has been cleared.</blockquote>", parse_mode=enums.ParseMode.HTML)

        clean_site = raw_site.replace("https://", "").replace("http://", "").strip("/")
        if not domain(clean_site):
            return await m.reply("❌ <b>Invalid domain format.</b>\nExample: <code>/base_site droplink.co</code>", parse_mode=enums.ParseMode.HTML)

        await update_user_info(user_id, {"base_site": clean_site})
        await m.reply(f"<blockquote>✅ <b>Base Site Updated</b>\n\n🌐 <b>Domain:</b> <code>{clean_site}</code></blockquote>", parse_mode=enums.ParseMode.HTML)

@Client.on_callback_query(filters.regex("^(close_data|open_settings_user|about|help|start)$"))
async def cb_handler(client: Client, query: CallbackQuery):
    from plugins.settings import clear_pending_input, edit_settings_message
    clear_pending_input(query.from_user.id)

    data = query.data
    settings = await db.get_bot_settings()
    raw_fsub_link = settings.get("fsub_channel_link") or FSUB_CHANNEL_LINK
    fsub_link = raw_fsub_link if is_valid_tg_url(raw_fsub_link) else FSUB_CHANNEL_LINK

    if data == "close_data":
        await query.answer()
        try:
            await query.message.delete()
        except Exception:
            pass

    elif data == "open_settings_user":
        if query.from_user.id in ADMINS:
            await query.answer()
            await edit_settings_message(query.message, settings)
        else:
            await query.answer("🔒 Settings are only accessible to Bot Admins.", show_alert=True)

    elif data == "about":
        await query.answer()
        buttons = [
            [
                InlineKeyboardButton("📖 Help", callback_data="help"),
                InlineKeyboardButton("⚙️ Settings", callback_data="open_settings_user")
            ],
            [
                InlineKeyboardButton("⬅️ Back", callback_data="start"),
                InlineKeyboardButton("🔒 Close", callback_data="close_data")
            ]
        ]
        me = (await client.get_me()).mention
        reply_markup = InlineKeyboardMarkup(buttons)
        try:
            if query.message.media:
                await query.message.edit_caption(
                    caption=script.ABOUT_TXT.format(me),
                    reply_markup=reply_markup,
                    parse_mode=enums.ParseMode.HTML
                )
            else:
                await query.message.edit_text(
                    text=script.ABOUT_TXT.format(me),
                    reply_markup=reply_markup,
                    disable_web_page_preview=True,
                    parse_mode=enums.ParseMode.HTML
                )
        except Exception:
            pass

    elif data == "help":
        await query.answer()
        buttons = [
            [
                InlineKeyboardButton("ℹ️ About", callback_data="about"),
                InlineKeyboardButton("⚙️ Settings", callback_data="open_settings_user")
            ],
            [
                InlineKeyboardButton("⬅️ Back", callback_data="start"),
                InlineKeyboardButton("🔒 Close", callback_data="close_data")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(buttons)
        try:
            if query.message.media:
                await query.message.edit_caption(
                    caption=script.HELP_TXT,
                    reply_markup=reply_markup,
                    parse_mode=enums.ParseMode.HTML
                )
            else:
                await query.message.edit_text(
                    text=script.HELP_TXT,
                    reply_markup=reply_markup,
                    disable_web_page_preview=True,
                    parse_mode=enums.ParseMode.HTML
                )
        except Exception:
            pass

    elif data == "start":
        await query.answer()
        buttons = []
        if is_valid_tg_url(fsub_link):
            buttons.append([InlineKeyboardButton("📢 Official Channel", url=fsub_link)])
        buttons.extend([
            [
                InlineKeyboardButton("💬 Support Group", url="https://t.me/SSBotsChatt"),
                InlineKeyboardButton("📖 Help", callback_data="help")
            ],
            [
                InlineKeyboardButton("ℹ️ About", callback_data="about"),
                InlineKeyboardButton("⚙️ Settings", callback_data="open_settings_user")
            ]
        ])
        reply_markup = InlineKeyboardMarkup(buttons)
        me = (await client.get_me()).mention
        user_mention = query.from_user.mention if query.from_user else "User"
        try:
            if query.message.media:
                await query.message.edit_caption(
                    caption=script.START_TXT.format(user_mention, me),
                    reply_markup=reply_markup,
                    parse_mode=enums.ParseMode.HTML
                )
            else:
                await query.message.edit_text(
                    text=script.START_TXT.format(user_mention, me),
                    reply_markup=reply_markup,
                    disable_web_page_preview=True,
                    parse_mode=enums.ParseMode.HTML
                )
        except Exception:
            pass

# Join Our Telegram Channel :- @SSBotsUpdates
# Subscribe YouTube Channel For More Bots Updates :- SunilWebTricks
# Ask Doubt Contact Me On telegram @Sunil_Sharma_2_0_Bot
