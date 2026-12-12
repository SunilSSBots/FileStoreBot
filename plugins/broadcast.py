# Join Our Telegram Channel :- @SSBotsUpdates
# Subscribe YouTube Channel For More Bots Updates :- SunilWebTricks
# Ask Doubt Contact Me On telegram @Sunil_Sharma_2_0_Bot

import asyncio
import datetime
import time
import logging
from pyrogram import Client, filters
from pyrogram.errors import InputUserDeactivated, UserIsBlocked, PeerIdInvalid, FloodWait
from plugins.dbusers import db
from config import ADMINS

logger = logging.getLogger(__name__)

async def broadcast_single_message(user_id: int, message):
    try:
        await message.copy(chat_id=user_id)
        return True, "Success"
    except FloodWait as e:
        await asyncio.sleep(e.value)
        return await broadcast_single_message(user_id, message)
    except InputUserDeactivated:
        await db.delete_user(int(user_id))
        return False, "Deleted"
    except UserIsBlocked:
        await db.delete_user(int(user_id))
        return False, "Blocked"
    except PeerIdInvalid:
        await db.delete_user(int(user_id))
        return False, "Error"
    except Exception as e:
        logger.error(f"Broadcast error for {user_id}: {e}")
        return False, "Error"

@Client.on_message(filters.command("broadcast") & filters.user(ADMINS) & filters.reply)
async def broadcast_handler(bot: Client, message):
    b_msg = message.reply_to_message
    if not b_msg:
        return await message.reply("⚠️ <b>𝐑ᴇᴘʟʏ ᴛᴏ ᴀ ᴍᴇssᴀɢᴇ ᴛᴏ ʙʀᴏᴀᴅᴄᴀsᴛ ɪᴛ.</b>")

    sts = await message.reply_text("<blockquote>📢 <b><u>𝐁ʀᴏᴀᴅᴄᴀsᴛ 𝐒ᴛᴀʀᴛᴇᴅ</u></b>\n\n𝐒ᴇɴᴅɪɴɢ ʏᴏᴜʀ ᴍᴇssᴀɢᴇ ᴛᴏ ᴀʟʟ ʀᴇɢɪsᴛᴇʀᴇᴅ ᴜsᴇʀs...</blockquote>")
    start_time = time.time()
    total_users = await db.total_users_count()

    done = 0
    blocked = 0
    deleted = 0
    failed = 0
    success = 0

    async for user in db.get_all_users():
        user_id = user.get("id")
        if not user_id:
            continue

        ok, reason = await broadcast_single_message(int(user_id), b_msg)
        if ok:
            success += 1
        else:
            if reason == "Blocked":
                blocked += 1
            elif reason == "Deleted":
                deleted += 1
            else:
                failed += 1

        done += 1
        if done % 20 == 0:
            try:
                await sts.edit(
                    f"<blockquote>📢 <b><u>𝐁ʀᴏᴀᴅᴄᴀsᴛ ɪɴ 𝐏ʀᴏɢʀᴇss</u></b>\n\n"
                    f"👥 <b>𝐓ᴏᴛᴀʟ 𝐔sᴇʀs:</b> {total_users}\n"
                    f"⏳ <b>𝐏ʀᴏᴄᴇssᴇᴅ:</b> {done} / {total_users}\n"
                    f"✅ <b>𝐒ᴜᴄᴄᴇss:</b> {success}\n"
                    f"🚫 <b>𝐁ʟᴏᴄᴋᴇᴅ:</b> {blocked}\n"
                    f"🗑️ <b>𝐃ᴇʟᴇᴛᴇᴅ 𝐀ᴄᴄᴏᴜɴᴛs:</b> {deleted}</blockquote>"
                )
            except Exception:
                pass

    time_taken = datetime.timedelta(seconds=int(time.time() - start_time))
    await sts.edit(
        f"<blockquote>✅ <b><u>𝐁ʀᴏᴀᴅᴄᴀsᴛ 𝐂ᴏᴍᴘʟᴇᴛᴇᴅ!</u></b>\n\n"
        f"⏱️ <b>𝐓ɪᴍᴇ 𝐓ᴀᴋᴇɴ:</b> {time_taken}\n"
        f"👥 <b>𝐓ᴏᴛᴀʟ 𝐔sᴇʀs:</b> {total_users}\n"
        f"✅ <b>𝐃ᴇʟɪᴠᴇʀᴇᴅ:</b> {success}\n"
        f"🚫 <b>𝐁ʟᴏᴄᴋᴇᴅ:</b> {blocked}\n"
        f"🗑️ <b>𝐃ᴇʟᴇᴛᴇᴅ:</b> {deleted}\n"
        f"⚠️ <b>𝐅ᴀɪʟᴇᴅ:</b> {failed}</blockquote>"
    )

# Join Our Telegram Channel :- @SSBotsUpdates
# Subscribe YouTube Channel For More Bots Updates :- SunilWebTricks
# Ask Doubt Contact Me On telegram @Sunil_Sharma_2_0_Bot
