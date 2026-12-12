# Join Our Telegram Channel :- @SSBotsUpdates
# Subscribe YouTube Channel For More Bots Updates :- SunilWebTricks
# Ask Doubt Contact Me On telegram @Sunil_Sharma_2_0_Bot

import os
import sys
import asyncio
import logging
from validators import domain as validate_domain
from pyrogram import Client, filters, enums
from pyrogram.errors import MessageNotModified
from pyrogram.types import (
    Message,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    CallbackQuery
)
from config import ADMINS, LOG_CHANNEL
from Script import script
from plugins.dbusers import db

logger = logging.getLogger(__name__)

# Tracks admins currently entering a setting value via interactive button prompts
# Structure: { admin_id: {"field": str, "menu_message": Message} }
PENDING_SETTINGS_INPUT: dict[int, dict] = {}


def build_settings_keyboard(settings: dict) -> InlineKeyboardMarkup:
    shortener_status = "🟢 ON" if settings.get("shortener_mode") else "🔴 OFF"
    deals_status = "🟢 ON" if settings.get("deals_mode") else "🔴 OFF"

    buttons = [
        [
            InlineKeyboardButton(f"⚡ Shortener: {shortener_status}", callback_data="toggle_shortener"),
            InlineKeyboardButton(f"🛍️ Deals Gate: {deals_status}", callback_data="toggle_deals"),
        ],
        [
            InlineKeyboardButton("📢 Force-Sub Channel", callback_data="input_fsub"),
            InlineKeyboardButton("🛍️ Deals Channel", callback_data="input_deals"),
        ],
        [
            InlineKeyboardButton("📂 Log Channel", callback_data="input_log"),
            InlineKeyboardButton("🔑 Shortener Setup", callback_data="input_shortener"),
        ],
        [
            InlineKeyboardButton("🔄 Restart Bot", callback_data="confirm_restart"),
            InlineKeyboardButton("♻️ Refresh", callback_data="refresh_settings"),
        ],
        [
            InlineKeyboardButton("⬅️ Back", callback_data="start"),
            InlineKeyboardButton("🔒 Close", callback_data="close_data"),
        ],
    ]
    return InlineKeyboardMarkup(buttons)


def format_settings_text(settings: dict) -> str:
    return script.SETTINGS_TXT.format(
        "🟢 Enabled" if settings.get("shortener_mode") else "🔴 Disabled",
        "🟢 Enabled" if settings.get("deals_mode") else "🔴 Disabled",
        settings.get("fsub_channel") or "Disabled",
        settings.get("deals_channel") or "Not Set",
        settings.get("log_channel") or LOG_CHANNEL or "Not Set",
        settings.get("shortener_url") or "Not Set",
        "Configured (Hidden)" if settings.get("shortener_api") else "Not Set",
    )


async def edit_panel_message(message: Message, text: str, reply_markup: InlineKeyboardMarkup):
    """Edits either a media caption or plain text message cleanly."""
    try:
        if message.media:
            await message.edit_caption(
                caption=text,
                reply_markup=reply_markup,
                parse_mode=enums.ParseMode.HTML,
            )
        else:
            await message.edit_text(
                text=text,
                reply_markup=reply_markup,
                disable_web_page_preview=True,
                parse_mode=enums.ParseMode.HTML,
            )
    except MessageNotModified:
        pass
    except Exception as e:
        logger.warning(f"Failed to edit settings panel message: {e}")


async def edit_settings_message(message: Message, settings: dict):
    await edit_panel_message(message, format_settings_text(settings), build_settings_keyboard(settings))


def clear_pending_input(user_id: int):
    PENDING_SETTINGS_INPUT.pop(user_id, None)


async def _auto_delete_notice(messages: list, delay: int = 8):
    await asyncio.sleep(delay)
    for msg in messages:
        try:
            if msg:
                await msg.delete()
        except Exception:
            pass


def _build_prompt_keyboard(field: str, allow_clear: bool = True) -> InlineKeyboardMarkup:
    rows = []
    if allow_clear:
        rows.append([InlineKeyboardButton("🗑️ Clear / Disable", callback_data=f"clear_{field}")])
    rows.append([InlineKeyboardButton("⬅️ Back to Settings", callback_data="cancel_setting_input")])
    return InlineKeyboardMarkup(rows)


def _get_prompt_details(field: str, settings: dict) -> tuple[str, InlineKeyboardMarkup]:
    if field == "fsub":
        current = settings.get("fsub_channel") or "Disabled"
        text = (
            "📢 <b>Configure Force-Subscribe Channel</b>\n\n"
            f"<blockquote><b>Current:</b> <code>{current}</code></blockquote>\n\n"
            "<b>Send any of the following in this chat:</b>\n"
            "• Forward a message from your channel\n"
            "• Send the channel ID (e.g. <code>-1002818525384</code>)\n"
            "• Send the username (e.g. <code>@SSBotsUpdates</code>)\n"
            "• Optional custom link: <code>-1002818525384 https://t.me/+invite</code>\n\n"
            "<i>Make sure the bot is Admin with Invite Users permission in that channel.</i>"
        )
        return text, _build_prompt_keyboard("fsub", allow_clear=True)

    if field == "deals":
        current = settings.get("deals_channel") or "Not Set"
        text = (
            "🛍️ <b>Configure Deals Channel</b>\n\n"
            f"<blockquote><b>Current:</b> <code>{current}</code></blockquote>\n\n"
            "<b>Send any of the following in this chat:</b>\n"
            "• Forward a message from your Deals channel\n"
            "• Send the channel ID (e.g. <code>-1002818525384</code>)\n"
            "• Send the username (e.g. <code>@Tg_Shoping</code>)\n"
            "• Optional custom link: <code>-1002818525384 https://t.me/+invite</code>\n\n"
            "<i>Users will be asked to join this channel when Deals Gate Mode is enabled.</i>"
        )
        return text, _build_prompt_keyboard("deals", allow_clear=True)

    if field == "log":
        current = settings.get("log_channel") or LOG_CHANNEL or "Not Set"
        text = (
            "📂 <b>Configure Storage / Log Channel</b>\n\n"
            f"<blockquote><b>Current:</b> <code>{current}</code></blockquote>\n\n"
            "<b>Send either of the following in this chat:</b>\n"
            "• Forward any message from your Storage/Log channel\n"
            "• Send the numeric channel ID (e.g. <code>-1002818525384</code>)\n\n"
            "<i>Make sure the bot is added as Admin in the storage channel.</i>"
        )
        return text, _build_prompt_keyboard("log", allow_clear=False)

    # field == "shortener"
    current_url = settings.get("shortener_url") or "Not Set"
    current_api = "Configured (Hidden)" if settings.get("shortener_api") else "Not Set"
    text = (
        "🔑 <b>Configure Global URL Shortener</b>\n\n"
        f"<blockquote><b>Domain:</b> <code>{current_url}</code>\n"
        f"<b>API Key:</b> <code>{current_api}</code></blockquote>\n\n"
        "<b>Send your domain and API key separated by a space:</b>\n"
        "<code>droplink.co YOUR_API_KEY</code>\n\n"
        "<i>This shortener is used whenever Shortener Mode is enabled.</i>"
    )
    return text, _build_prompt_keyboard("shortener", allow_clear=True)


@Client.on_message(filters.command("settings") & filters.user(ADMINS))
async def settings_command_handler(client: Client, message: Message):
    clear_pending_input(message.from_user.id)
    settings = await db.get_bot_settings()
    await message.reply(
        text=format_settings_text(settings),
        reply_markup=build_settings_keyboard(settings),
        disable_web_page_preview=True,
        parse_mode=enums.ParseMode.HTML,
    )


@Client.on_message(filters.command("restart") & filters.user(ADMINS))
async def restart_command_handler(client: Client, message: Message):
    clear_pending_input(message.from_user.id)
    msg = await message.reply(
        "<blockquote>🔄 <b>Restarting Bot System...</b>\n\n"
        "⚡ <i>Please wait a few seconds while the process reboots.</i></blockquote>",
        parse_mode=enums.ParseMode.HTML,
    )
    try:
        with open("restart_msg.txt", "w") as f:
            f.write(f"{msg.chat.id}:{msg.id}")
    except Exception:
        pass
    os.execl(sys.executable, sys.executable, *sys.argv)


async def _is_awaiting_setting(_, __, message: Message) -> bool:
    if not message.from_user or message.from_user.id not in PENDING_SETTINGS_INPUT:
        return False
    # Allow slash commands (except /cancel) to pass through cleanly after clearing pending state
    if message.text and message.text.startswith("/"):
        cmd = message.text.strip().split()[0].lower()
        if cmd == "/cancel":
            return True
        clear_pending_input(message.from_user.id)
        return False
    return True


@Client.on_message(filters.private & filters.user(ADMINS) & filters.create(_is_awaiting_setting), group=-2)
async def settings_value_input_handler(client: Client, message: Message):
    admin_id = message.from_user.id
    state = PENDING_SETTINGS_INPUT.get(admin_id)
    if not state:
        return

    field = state["field"]
    menu_msg: Message = state["menu_message"]
    raw_text = (message.text or message.caption or "").strip()

    try:
        if raw_text.lower() in ("/cancel", "cancel"):
            clear_pending_input(admin_id)
            settings = await db.get_bot_settings()
            await edit_settings_message(menu_msg, settings)
            notice = await message.reply("❌ <b>Cancelled.</b> Returned to Settings.", parse_mode=enums.ParseMode.HTML)
            asyncio.create_task(_auto_delete_notice([notice, message], delay=4))
            return

        from plugins.commands import parse_channel_id, get_invite_link, is_valid_tg_url

        forwarded_chat = getattr(message, "forward_from_chat", None)
        if not forwarded_chat:
            origin = getattr(message, "forward_origin", None)
            forwarded_chat = getattr(origin, "chat", None)

        if field in ("fsub", "deals"):
            parts = raw_text.split() if raw_text else []
            custom_link = ""

            if forwarded_chat and forwarded_chat.id:
                parsed_ch = forwarded_chat.id
                if getattr(forwarded_chat, "username", None):
                    custom_link = f"https://t.me/{forwarded_chat.username}"
            elif parts:
                parsed_ch = parse_channel_id(parts[0])
                if len(parts) >= 2 and is_valid_tg_url(parts[1]):
                    custom_link = parts[1].strip()
            else:
                parsed_ch = None

            if not parsed_ch:
                err = await message.reply(
                    "⚠️ <b>Invalid channel input.</b>\n"
                    "Forward a channel message or send a valid channel ID (<code>-100...</code>) or <code>@username</code>.",
                    parse_mode=enums.ParseMode.HTML,
                )
                asyncio.create_task(_auto_delete_notice([err, message], delay=8))
                return

            resolved_link = custom_link if is_valid_tg_url(custom_link) else ""
            if not resolved_link:
                resolved_link = await get_invite_link(client, parsed_ch) or ""
            if not resolved_link and isinstance(parsed_ch, str):
                resolved_link = f"https://t.me/{parsed_ch.lstrip('@')}"

            if field == "fsub":
                await db.update_bot_settings({
                    "fsub_channel": str(parsed_ch),
                    "fsub_channel_link": resolved_link,
                })
                label = "Force-Sub Channel"
            else:
                await db.update_bot_settings({
                    "deals_channel": str(parsed_ch),
                    "deals_channel_link": resolved_link,
                })
                label = "Deals Channel"

            clear_pending_input(admin_id)
            settings = await db.get_bot_settings()
            await edit_settings_message(menu_msg, settings)

            warn = "" if resolved_link else "\n⚠️ <i>Bot couldn't create an invite link yet—ensure the bot is Admin with Invite Users permission.</i>"
            notice = await message.reply(
                f"<blockquote>✅ <b>{label} Updated</b>\n\n"
                f"• <b>Channel:</b> <code>{parsed_ch}</code>\n"
                f"• <b>Invite Link:</b> <code>{resolved_link or 'Auto-generated at runtime'}</code>{warn}</blockquote>",
                disable_web_page_preview=True,
                parse_mode=enums.ParseMode.HTML,
            )
            asyncio.create_task(_auto_delete_notice([notice, message], delay=10))
            return

        if field == "log":
            if forwarded_chat and forwarded_chat.id:
                ch_id = int(forwarded_chat.id)
            else:
                try:
                    ch_id = int(raw_text.split()[0])
                except (ValueError, IndexError):
                    err = await message.reply(
                        "⚠️ <b>Invalid Log Channel ID.</b>\n"
                        "Forward a message from your storage channel or send a numeric ID like <code>-1002818525384</code>.",
                        parse_mode=enums.ParseMode.HTML,
                    )
                    asyncio.create_task(_auto_delete_notice([err, message], delay=8))
                    return

            await db.update_bot_settings({"log_channel": ch_id})
            clear_pending_input(admin_id)
            settings = await db.get_bot_settings()
            await edit_settings_message(menu_msg, settings)

            notice = await message.reply(
                f"<blockquote>✅ <b>Log Channel Updated</b>\n\n"
                f"• <b>Storage ID:</b> <code>{ch_id}</code></blockquote>",
                parse_mode=enums.ParseMode.HTML,
            )
            asyncio.create_task(_auto_delete_notice([notice, message], delay=8))
            return

        if field == "shortener":
            parts = raw_text.split()
            if len(parts) < 2:
                err = await message.reply(
                    "⚠️ <b>Invalid format.</b>\n"
                    "Send both domain and API key separated by a space:\n"
                    "<code>droplink.co YOUR_API_KEY</code>",
                    parse_mode=enums.ParseMode.HTML,
                )
                asyncio.create_task(_auto_delete_notice([err, message], delay=8))
                return

            domain_val = parts[0].strip().replace("https://", "").replace("http://", "").strip("/")
            api_val = parts[1].strip()

            if not validate_domain(domain_val):
                err = await message.reply(
                    "⚠️ <b>Invalid domain name.</b>\n"
                    "Example: <code>droplink.co YOUR_API_KEY</code>",
                    parse_mode=enums.ParseMode.HTML,
                )
                asyncio.create_task(_auto_delete_notice([err, message], delay=8))
                return

            await db.update_bot_settings({
                "shortener_url": domain_val,
                "shortener_api": api_val,
            })
            clear_pending_input(admin_id)
            settings = await db.get_bot_settings()
            await edit_settings_message(menu_msg, settings)

            notice = await message.reply(
                f"<blockquote>✅ <b>Shortener Configuration Updated</b>\n\n"
                f"• <b>Domain:</b> <code>{domain_val}</code>\n"
                f"• <b>API Key:</b> <code>Configured</code></blockquote>",
                parse_mode=enums.ParseMode.HTML,
            )
            asyncio.create_task(_auto_delete_notice([notice, message], delay=8))
            return
    except Exception as e:
        logger.error(f"Error handling settings input for field '{field}': {e}", exc_info=True)
        await message.reply(
            f"❌ <b>Failed to save setting:</b> <code>{e}</code>",
            parse_mode=enums.ParseMode.HTML,
        )
    finally:
        # Must be raised AFTER processing finishes so genlink.py in group=0 does not run
        message.stop_propagation()


@Client.on_callback_query(
    filters.regex(
        "^(toggle_shortener|toggle_deals|refresh_settings|"
        "input_fsub|input_deals|input_log|input_shortener|"
        "clear_fsub|clear_deals|clear_shortener|"
        "cancel_setting_input|confirm_restart|trigger_restart)$"
    ),
    group=-1,
)
async def settings_callback_handler(client: Client, query: CallbackQuery):
    admin_id = query.from_user.id
    if admin_id not in ADMINS:
        return await query.answer("🔒 Only bot admins can manage settings.", show_alert=True)

    data = query.data
    settings = await db.get_bot_settings()

    if data == "toggle_shortener":
        clear_pending_input(admin_id)
        new_val = not settings.get("shortener_mode", False)
        await db.update_bot_settings({"shortener_mode": new_val})
        settings["shortener_mode"] = new_val
        status_txt = "Enabled" if new_val else "Disabled"
        await query.answer(f"⚡ Shortener Mode {status_txt}", show_alert=False)
        await edit_settings_message(query.message, settings)

    elif data == "toggle_deals":
        clear_pending_input(admin_id)
        new_val = not settings.get("deals_mode", False)
        await db.update_bot_settings({"deals_mode": new_val})
        settings["deals_mode"] = new_val
        status_txt = "Enabled" if new_val else "Disabled"
        await query.answer(f"🛍️ Deals Gate Mode {status_txt}", show_alert=False)
        await edit_settings_message(query.message, settings)

    elif data == "refresh_settings":
        clear_pending_input(admin_id)
        await query.answer("♻️ Settings refreshed", show_alert=False)
        await edit_settings_message(query.message, settings)

    elif data in ("input_fsub", "input_deals", "input_log", "input_shortener"):
        field = data.replace("input_", "")
        PENDING_SETTINGS_INPUT[admin_id] = {
            "field": field,
            "menu_message": query.message,
        }
        await query.answer("✏️ Send the new value in chat", show_alert=False)
        prompt_text, prompt_markup = _get_prompt_details(field, settings)
        await edit_panel_message(query.message, prompt_text, prompt_markup)

    elif data == "cancel_setting_input":
        clear_pending_input(admin_id)
        await query.answer("⬅️ Back to Settings", show_alert=False)
        await edit_settings_message(query.message, settings)

    elif data == "clear_fsub":
        clear_pending_input(admin_id)
        await db.update_bot_settings({"fsub_channel": "", "fsub_channel_link": ""})
        settings["fsub_channel"] = ""
        settings["fsub_channel_link"] = ""
        await query.answer("🗑️ Force-Sub disabled", show_alert=False)
        await edit_settings_message(query.message, settings)

    elif data == "clear_deals":
        clear_pending_input(admin_id)
        await db.update_bot_settings({"deals_channel": "", "deals_channel_link": ""})
        settings["deals_channel"] = ""
        settings["deals_channel_link"] = ""
        await query.answer("🗑️ Deals channel cleared", show_alert=False)
        await edit_settings_message(query.message, settings)

    elif data == "clear_shortener":
        clear_pending_input(admin_id)
        await db.update_bot_settings({"shortener_url": "", "shortener_api": ""})
        settings["shortener_url"] = ""
        settings["shortener_api"] = ""
        await query.answer("🗑️ Shortener credentials cleared", show_alert=False)
        await edit_settings_message(query.message, settings)

    elif data == "confirm_restart":
        clear_pending_input(admin_id)
        await query.answer()
        confirm_markup = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("✅ Confirm Restart", callback_data="trigger_restart"),
                InlineKeyboardButton("⬅️ Cancel", callback_data="cancel_setting_input"),
            ]
        ])
        await edit_panel_message(
            query.message,
            "🔄 <b>Confirm System Restart</b>\n\n"
            "<blockquote>Are you sure you want to reboot the bot process?\n"
            "The bot will be back online in a few seconds.</blockquote>",
            confirm_markup,
        )

    elif data == "trigger_restart":
        clear_pending_input(admin_id)
        await query.answer("🔄 Restarting bot...", show_alert=True)
        msg = await query.message.reply(
            "<blockquote>🔄 <b>Restarting Bot System...</b>\n\n"
            "⚡ <i>Please wait a few seconds while the process reboots.</i></blockquote>",
            parse_mode=enums.ParseMode.HTML,
        )
        try:
            with open("restart_msg.txt", "w") as f:
                f.write(f"{msg.chat.id}:{msg.id}")
        except Exception:
            pass
        os.execl(sys.executable, sys.executable, *sys.argv)

# Join Our Telegram Channel :- @SSBotsUpdates
# Subscribe YouTube Channel For More Bots Updates :- SunilWebTricks
# Ask Doubt Contact Me On telegram @Sunil_Sharma_2_0_Bot
