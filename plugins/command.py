import os
import random
import asyncio
import time
import re
import pytz
import logging
import datetime
from Script import script
from database.users_db import db
from pyrogram import Client, filters, enums
from pyrogram.errors import FloodWait, UserIsBlocked, InputUserDeactivated
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message, CallbackQuery
from info import (
    LOG_CHANNEL, PREMIUM_LOGS, ADMINS, FSUB, BIN_CHANNEL,
    SUPPORT, CHANNEL, PICS, FILE_PIC, FILE_CAPTION,
    QR_CODE
)
from plugins.utils import is_user_joined
from plugins.batch import decode
from web.utils import StartTime, __version__
from plugins.check_verification import av_x_verification, verify_user_on_start
from utils import temp, get_size, get_readable_time, auto_delete_message

logger = logging.getLogger(__name__)


@Client.on_message(filters.command("start") & filters.incoming)
async def start(client, message):
    user_id = message.from_user.id
    mention = message.from_user.mention
    me2 = temp.B_NAME

    if len(message.command) > 1:
        argument = message.command[1]
    else:
        argument = None

    if argument and (argument.startswith('voidx') or argument.startswith('avbotz')):
        await verify_user_on_start(client, message)
        return

    is_referral = argument and argument.startswith("reff_")

    if FSUB and not is_referral:
        try:
            if not await is_user_joined(client, message):
                return
        except FloodWait as e:
            await asyncio.sleep(e.value)
            if not await is_user_joined(client, message):
                return

    user_existed = await db.is_user_exist(user_id)
    if not user_existed:
        await db.add_user(user_id, message.from_user.first_name)
        await client.send_message(
            LOG_CHANNEL,
            script.LOG_TEXT.format(me2, user_id, mention)
        )

    if argument == "help":
        buttons = [[InlineKeyboardButton('• ᴄʟᴏsᴇ •', callback_data='close_data')]]
        await message.reply_text(
            text=script.HELP2_TXT,
            reply_markup=InlineKeyboardMarkup(buttons),
            disable_web_page_preview=True
        )
        return

    if not argument or argument == "start":
        buttons = [
            [
                InlineKeyboardButton('• ᴜᴘᴅᴀᴛᴇᴅ •', url=CHANNEL),
                InlineKeyboardButton('• sᴜᴘᴘᴏʀᴛ •', url=SUPPORT)
            ],
            [
                InlineKeyboardButton('• ʜᴇʟᴘ •', callback_data='help'),
                InlineKeyboardButton('• ᴀʙᴏᴜᴛ •', callback_data='about')
            ],
            [
                InlineKeyboardButton(
                    '✨ ʙᴜʏ ꜱᴜʙꜱᴄʀɪᴘᴛɪᴏɴ : ʀᴇᴍᴏᴠᴇ ᴀᴅꜱ ✨',
                    callback_data="premium_info"
                )
            ],
            [
                InlineKeyboardButton(
                    '🎁 ʀᴇғᴇʀ & ᴇᴀʀɴ 🎁',
                    callback_data="reffff"
                )
            ]
        ]

        await message.reply_photo(
            photo=PICS,
            caption=script.START_TXT.format(mention, temp.U_NAME),
            reply_markup=InlineKeyboardMarkup(buttons)
        )
        return

    if argument and argument.startswith("reff_"):
        try:
            inviter_id = int(argument.split("_")[1])
        except ValueError:
            return await message.reply_text("Invalid Refer Link!")

        if inviter_id == user_id:
            return await message.reply_text("<b>You cannot refer yourself!</b>")

        if await db.is_user_in_list(user_id):
            return await message.reply_text("<b>You have already been invited!</b>")

        if user_existed:
            return await message.reply_text("<b>You are already a user!</b>")

        try:
            inviter = await client.get_users(inviter_id)
        except Exception:
            return await message.reply_text("Invalid Inviter ID.")

        current_points = await db.get_refer_points(inviter_id)
        new_total = current_points + 10

        await message.reply_text(f"You have been successfully invited by {inviter.mention}!")

        if new_total >= 100:
            await db.add_refer_points(inviter_id, 0)
            seconds = 2592000
            expiry_time = datetime.datetime.now() + datetime.timedelta(seconds=seconds)
            user_data = {"id": inviter_id, "expiry_time": expiry_time}
            await db.update_user(user_data)
            await client.send_message(
                PREMIUM_LOGS,
                script.PREMIUM_REFERRAL_LOG.format(
                    inviter=inviter.mention,
                    inviter_id=inviter_id,
                    user=mention,
                    user_id=user_id
                )
            )
            await client.send_message(
                chat_id=inviter_id,
                text=f"🎉 Congratulations {inviter.mention}!\n\nYou collected 100 Points and won 1 Month Premium Subscription!"
            )
        else:
            await db.add_refer_points(inviter_id, new_total)
            await client.send_message(
                chat_id=inviter_id,
                text=f"✈️ New Referral!\n\n{mention} joined via your link.\n➕ +10 Points\n💰 Total: {new_total}"
            )
        return

    if argument and argument != "start":
        try:
            decoded_data = decode(argument)
        except Exception:
            return

        if decoded_data and decoded_data.startswith("batch-"):
            if FSUB:
                if not await is_user_joined(client, message):
                    return

            if not await db.has_premium_access(user_id):
                verified = await av_x_verification(client, message)
                if not verified:
                    return

            try:
                _, start_id, end_id = decoded_data.split("-")
                start_id = int(start_id)
                end_id = int(end_id)
                status_msg = await message.reply_text(
                    "🔄 Processing Batch Request...\n"
                    "Sending your files"
                )
                for i in range(start_id, end_id + 1):
                    try:
                        msg_obj = await client.get_messages(int(BIN_CHANNEL), i)
                        if not msg_obj or msg_obj.empty:
                            continue

                        file_name = "File"
                        if msg_obj.video:
                            file_name = msg_obj.video.file_name
                        elif msg_obj.document:
                            file_name = msg_obj.document.file_name
                        elif msg_obj.audio:
                            file_name = msg_obj.audio.file_name
                        if not file_name:
                            file_name = "File"

                        caption = FILE_CAPTION.format(CHANNEL, file_name)
                        file_btn = InlineKeyboardMarkup(
                            [[InlineKeyboardButton("🔴 Watch Online & Fast Download 🔴", callback_data=f'stream#{i}')]]
                        )
                        sent_msg = await client.copy_message(
                            chat_id=user_id,
                            from_chat_id=int(BIN_CHANNEL),
                            message_id=i,
                            caption=caption,
                            reply_markup=file_btn
                        )
                        asyncio.create_task(auto_delete_message(sent_msg, 600))
                        await asyncio.sleep(1.5)

                    except FloodWait as e:
                        await status_msg.edit(f"⏳ High Traffic: Waiting {e.value}s...")
                        await asyncio.sleep(e.value + 2)
                    except Exception:
                        pass

                await status_msg.delete()
                warn_msg = await message.reply_text(
                    f"✅ All Files Complete!\n\n"
                    f"⚠️ IMPORTANT: Files will be DELETED in 10 Minutes.\n"
                    f"📥 Forward to Saved Messages NOW!"
                )
                asyncio.create_task(auto_delete_message(warn_msg, 600))
                return
            except Exception as e:
                await message.reply_text(f"❌ Error: {e}")
                return

        if argument.startswith("file_"):
            if FSUB:
                if not await is_user_joined(client, message):
                    return

            if not await db.has_premium_access(user_id):
                verified = await av_x_verification(client, message)
                if not verified:
                    return

            try:
                _, file_id = argument.split("_", 1)
            except ValueError:
                return await message.reply("<b>⚠️ Invalid File Link!</b>")

            original_message = await client.get_messages(int(BIN_CHANNEL), int(file_id))
            media = original_message.document or original_message.video or original_message.audio
            caption = None
            if media:
                file_name = getattr(media, "file_name", "Unnamed File") or "Unnamed File"
                try:
                    caption = FILE_CAPTION.format(channel=CHANNEL, file_name=file_name)
                except Exception:
                    caption = FILE_CAPTION.format(CHANNEL, file_name)

            btn_markup = InlineKeyboardMarkup(
                [[InlineKeyboardButton("🔴 Watch Online & Fast Download 🔴", callback_data=f'stream#{file_id}')]]
            )
            sent_msg = await client.copy_message(
                chat_id=user_id,
                from_chat_id=int(BIN_CHANNEL),
                message_id=int(file_id),
                caption=caption,
                reply_markup=btn_markup
            )
            warn_msg = await message.reply_text(
                f"⚠️ IMPORTANT: File will be DELETED in 10 Minutes.\n"
                f"📥 Forward to Saved Messages!",
                quote=True
            )
            asyncio.create_task(auto_delete_message(sent_msg, 600))
            asyncio.create_task(auto_delete_message(warn_msg, 600))
            return


# ═══════════════════════════════════════════════════════════
# PREMIUM / PLAN HANDLERS — QR_CODE image use hoti hai
# ═══════════════════════════════════════════════════════════

@Client.on_message(filters.command("plan") & filters.private)
async def plan_command(client, message):
    mention = message.from_user.mention

    buttons = [[
        InlineKeyboardButton('• ᴄʟᴏsᴇ •', callback_data='close_data')
    ]]

    await message.reply_photo(
        photo=QR_CODE,
        caption=script.CHECK_PLAN_TXT.format(mention),
        reply_markup=InlineKeyboardMarkup(buttons),
        parse_mode=enums.ParseMode.HTML
    )


@Client.on_callback_query(filters.regex("^premium_info$"))
async def premium_info_callback(client, callback_query):
    mention = callback_query.from_user.mention

    buttons = [[
        InlineKeyboardButton('• ᴄʟᴏsᴇ •', callback_data='close_data')
    ]]

    try:
        await callback_query.message.reply_photo(
            photo=QR_CODE,
            caption=script.CHECK_PLAN_TXT.format(mention),
            reply_markup=InlineKeyboardMarkup(buttons),
            parse_mode=enums.ParseMode.HTML
        )
    except Exception as e:
        logger.error(f"premium_info error: {e}")
        await callback_query.message.reply_text(
            text=script.CHECK_PLAN_TXT.format(mention),
            reply_markup=InlineKeyboardMarkup(buttons),
            parse_mode=enums.ParseMode.HTML,
            disable_web_page_preview=True
        )

    await callback_query.answer()


@Client.on_callback_query(filters.regex("^help$"))
async def help_callback(client, callback_query):
    buttons = [[
        InlineKeyboardButton('• ᴄʟᴏsᴇ •', callback_data='close_data')
    ]]

    await callback_query.message.reply_text(
        text=script.HELP2_TXT,
        reply_markup=InlineKeyboardMarkup(buttons),
        disable_web_page_preview=True
    )
    await callback_query.answer()


@Client.on_callback_query(filters.regex("^about$"))
async def about_callback(client, callback_query):
    buttons = [[
        InlineKeyboardButton('💻 sᴏᴜʀᴄᴇ ᴄᴏᴅᴇ', url='https://t.me/VoidXDevs')
    ], [
        InlineKeyboardButton('• ᴄʟᴏsᴇ •', callback_data='close_data')
    ]]

    await callback_query.message.reply_text(
        text=script.ABOUT_TXT.format(
            temp.B_NAME,
            temp.B_NAME,
            get_readable_time(time.time() - StartTime),
            __version__
        ),
        reply_markup=InlineKeyboardMarkup(buttons),
        disable_web_page_preview=True
    )
    await callback_query.answer()


@Client.on_callback_query(filters.regex("^close_data$"))
async def close_data_callback(client, callback_query):
    try:
        await callback_query.message.delete()
    except Exception:
        pass
    await callback_query.answer()


@Client.on_callback_query(filters.regex("^reffff$"))
async def refer_callback(client, callback_query):
    user_id = callback_query.from_user.id
    mention = callback_query.from_user.mention

    points = await db.get_refer_points(user_id)
    refer_link = f"https://t.me/{temp.U_NAME}?start=reff_{user_id}"

    buttons = [[
        InlineKeyboardButton('• ᴄʟᴏsᴇ •', callback_data='close_data')
    ]]

    await callback_query.message.reply_text(
        text=script.REFER_TEXT.format(mention, points, refer_link),
        reply_markup=InlineKeyboardMarkup(buttons),
        disable_web_page_preview=True
    )
    await callback_query.answer()


# ═══════════════════════════════════════════════════════════
# ADMIN COMMANDS
# ═══════════════════════════════════════════════════════════

@Client.on_message(filters.command("add_point") & filters.user(ADMINS))
async def add_points_admin(client, message):
    try:
        parts = message.text.split()
        if len(parts) != 3:
            return await message.reply("Usage: `/add_point user_id amount`")

        user_id = int(parts[1])
        amount = int(parts[2])

        try:
            usr = await client.get_users(user_id)
            u_name = usr.first_name
            u_mention = usr.mention
            u_username = f"@{usr.username}" if usr.username else "N/A"
        except Exception:
            u_name = "Unknown"
            u_mention = f"`{user_id}`"
            u_username = "N/A"

        new_balance = await db.change_points(user_id, amount)

        if new_balance >= 100:
            await db.add_refer_points(user_id, 0)
            seconds = 2592000
            expiry_time = datetime.datetime.now() + datetime.timedelta(seconds=seconds)
            await db.update_user({"id": user_id, "expiry_time": expiry_time})

            await client.send_message(
                PREMIUM_LOGS,
                script.PREMIUM_POINTS_LOG.format(
                    user=u_mention, name=u_name, uid=user_id,
                    username=u_username,
                    added_by=message.from_user.mention,
                    points=amount
                )
            )

            await message.reply(
                f"✅ Points Added & Premium Activated!\n\n"
                f"👤 User: {u_mention}\n"
                f"💰 Added: {amount}\n"
                f"🎉 User upgraded to Premium for 1 Month!\n"
                f"📢 Log sent to Channel."
            )

            try:
                await client.send_message(
                    chat_id=user_id,
                    text=(
                        f"🎉 Congratulations!\n\n"
                        f"Admin added {amount} points to your wallet.\n"
                        f"You reached 100 Points target!\n\n"
                        f"💎 1 Month Premium Subscription Activated!"
                    )
                )
            except Exception:
                await message.reply("⚠️ Premium given, but failed to DM user.")

        else:
            await client.send_message(
                PREMIUM_LOGS,
                script.POINTS_ADDED_LOG.format(
                    user=u_mention, name=u_name, uid=user_id,
                    added_by=message.from_user.mention,
                    amount=amount, balance=new_balance
                )
            )

            try:
                await client.send_message(
                    chat_id=user_id,
                    text=(
                        f"🎉 Congratulations!\n\n"
                        f"Admin added {amount} points to your wallet. 💰\n"
                        f"🔢 Current Balance: {new_balance}\n"
                        f"🎯 Goal: Reach 100 Points for Free Premium!"
                    )
                )
                user_notified = "User Notified ✅"
            except Exception:
                user_notified = "Failed to DM User ❌"

            await message.reply(
                f"✅ Added {amount} points.\n"
                f"👤 User: {u_mention}\n"
                f"🔢 Balance: {new_balance}\n"
                f"📢 Log sent & {user_notified}"
            )

    except Exception as e:
        await message.reply(f"Error: {e}")


@Client.on_message(filters.command("remove_point") & filters.user(ADMINS))
async def remove_points_admin(client, message):
    try:
        parts = message.text.split()
        if len(parts) != 3:
            return await message.reply("Usage: `/remove_point user_id amount`")

        user_id = int(parts[1])
        amount = int(parts[2])

        new_balance = await db.change_points(user_id, -amount)
        await message.reply(f"✅ Removed {amount} points.\nUser: `{user_id}`\nBalance: {new_balance}")
    except Exception as e:
        await message.reply(f"Error: {e}")


@Client.on_message(filters.command("about"))
async def about(client, message):
    buttons = [[
        InlineKeyboardButton('💻 sᴏᴜʀᴄᴇ ᴄᴏᴅᴇ', url='https://t.me/VoidXDevs')
    ], [
        InlineKeyboardButton('• ᴄʟᴏsᴇ •', callback_data='close_data')
    ]]

    await message.reply_text(
        text=script.ABOUT_TXT.format(
            temp.B_NAME, temp.B_NAME,
            get_readable_time(time.time() - StartTime),
            __version__
        ),
        disable_web_page_preview=True,
        reply_markup=InlineKeyboardMarkup(buttons)
    )


@Client.on_message(filters.command("help"))
async def help(client, message):
    btn = [[
        InlineKeyboardButton('• ᴄʟᴏsᴇ •', callback_data='close_data')
    ]]

    await message.reply_text(
        text=script.HELP2_TXT,
        disable_web_page_preview=True,
        reply_markup=InlineKeyboardMarkup(btn)
    )


@Client.on_message(filters.private & filters.command("files"))
async def list_user_files(client, message: Message):
    user_id = message.from_user.id
    files = await db.files.find({"user_id": user_id}).to_list(length=100)

    if not files:
        return await message.reply_text("❌ You haven't uploaded any files.")

    page = 1
    per_page = 7
    start = (page - 1) * per_page
    end = start + per_page
    total_pages = (len(files) + per_page - 1) // per_page

    btns = []
    for f in files[start:end]:
        name = f["file_name"][:40]
        btns.append([InlineKeyboardButton(name, callback_data=f"sendfile_{f['file_id']}")])

    nav_btns = []
    if page < total_pages:
        nav_btns.append(InlineKeyboardButton("➡️ Next", callback_data=f"filespage_{page + 1}"))
    nav_btns.append(InlineKeyboardButton("❌ Close ❌", callback_data="close_data"))
    btns.append(nav_btns)

    await message.reply_photo(
        photo=FILE_PIC,
        caption=f"📁 Total files: {len(files)} | Page {page}/{total_pages}",
        reply_markup=InlineKeyboardMarkup(btns)
    )


@Client.on_message(filters.private & filters.command("del_files"))
async def delete_files_list(client, message):
    user_id = message.from_user.id
    files = await db.files.find({"user_id": user_id}).to_list(length=100)

    if not files:
        return await message.reply_text("❌ You haven't uploaded any files.")

    page = 1
    per_page = 7
    start = (page - 1) * per_page
    end = start + per_page
    total_pages = (len(files) + per_page - 1) // per_page

    btns = []
    for f in files[start:end]:
        name = f["file_name"][:40]
        btns.append([InlineKeyboardButton(name, callback_data=f"deletefile_{f['file_id']}")])

    nav_btns = []
    if page < total_pages:
        nav_btns.append(InlineKeyboardButton("➡️ Next", callback_data=f"delfilespage_{page + 1}"))
    nav_btns.append(InlineKeyboardButton("❌ Close ❌", callback_data="close_data"))
    btns.append(nav_btns)

    await message.reply_photo(
        photo=FILE_PIC,
        caption=f"📁 Total files: {len(files)} | Page {page}/{total_pages}",
        reply_markup=InlineKeyboardMarkup(btns)
    )
