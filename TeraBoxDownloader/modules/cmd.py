import re
import os
import psutil
import aria2p
import time
import asyncio
from pyrogram.filters import command, private, user, create
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, CallbackQuery, Message
from pyrogram import Client, filters
from urllib.parse import urlparse
from pyrogram import __version__ as pyroversion
from truelink import TrueLinkResolver
from TeraBoxDownloader import bot, Var, __version__, StartTime, LOGS, BUTTONS_PER_PAGE, VALID_DOMAINS, resolver, aria2, active_downloads, folder_processing_lock, user_folder_selections, folder_processing, folder_task_queue, download_lock, lock
from TeraBoxDownloader.core.database import db
from terabox import script
from TeraBoxDownloader.core.add_user_to_db import add_user_to_database
from TeraBoxDownloader.core.check_user_status import handle_user_status
from TeraBoxDownloader.core.broadcast import broadcast_messages, temp, get_readable_time
from TeraBoxDownloader.core.func_utils import is_fsubbed, get_fsubs, editMessage, sendMessage, new_task, is_valid_url, generate_buttons
from TeraBoxDownloader.helper.utils import wait_for_download, add_download, handle_download_and_send, get_user_cookie, validate_terabox_cookie
from TeraBoxDownloader.helper.terabox_resolver import TrueLinkResolverWithCookies

@bot.on_message(command('start') & private)
@new_task
async def start_msg(client, message: Message):
    await add_user_to_database(client, message)
    uid = message.from_user.id
    from_user = message.from_user
    txtargs = message.text.split()
    temp_msg = await sendMessage(message, "<i>Connecting...</i>")
    
    if not await is_fsubbed(uid):
        txt, btns, fsub_pic = await get_fsubs(uid, txtargs)
        return await client.send_photo(chat_id=uid, photo=Var.START_PHOTO, caption=txt, reply_markup=InlineKeyboardMarkup(btns))
        
    btns = []
    if Var.START_BUTTONS:
        for elem in Var.START_BUTTONS.split():
            try:
                bt, link = elem.split('|', maxsplit=1)
            except ValueError:
                continue
            if is_valid_url(link):
                button = InlineKeyboardButton(bt, url=link)
            else:
                button = InlineKeyboardButton(bt, callback_data=link)
            if btns and len(btns[-1]) == 1:
                btns[-1].append(button)
            else:
                btns.append([button]) 

    smsg = Var.START_MSG.format(
        uptime=get_readable_time(time.time() - StartTime), 
        version=__version__,
        first_name=from_user.first_name,
        last_name=from_user.last_name,
        mention=from_user.mention, 
        user_id=from_user.id
    )
    
    if Var.START_PHOTO:
        await message.reply_photo(
            photo=Var.START_PHOTO,
            caption=smsg,
            reply_markup=InlineKeyboardMarkup(btns) if btns else None
        )
    else:
        await sendMessage(message, smsg, InlineKeyboardMarkup(btns) if btns else None)
    await temp_msg.delete()

@bot.on_message(command('log') & private & user(Var.ADMINS))
@new_task
async def _log(client, message: Message):
    try:
        await message.reply_document("log.txt", quote=True)
    except FileNotFoundError:
        await sendMessage(message, "<b>No log file found.</b>")
        
@bot.on_message(command('status') & private & user(Var.ADMINS))
@new_task
async def stats(client, message: Message):
    users = await db.total_users_count()
    await client.send_message(message.chat.id, f"𝗧𝗼𝘁𝗮𝗹 𝗨𝘀𝗲𝗿𝘀: {users}")

@bot.on_message(filters.command(["broadcast", "pin_broadcast"]) & user(Var.ADMINS) & filters.reply)
@new_task
async def users_broadcast(client, message: Message):
    if lock.locked():
        return await sendMessage(message, "Broadcast in progress, please wait.")
    pin = message.command[0] == "pin_broadcast"
    users = await db.get_all_users()
    b_msg = message.reply_to_message
    b_sts = await sendMessage(message, "Starting broadcast...")
    total_users = await db.total_users_count()
    done, success, failed = 0, 0, 0
    start_time = time.time()

    async with lock:
        async for user in users:
            try:
                sts = await broadcast_messages(int(user['id']), b_msg, pin)
                if sts == "Success":
                    success += 1
                elif sts == "Error":
                    failed += 1
            except Exception:
                failed += 1
            done += 1
            if done % 20 == 0:
                time_taken = get_readable_time(time.time() - start_time)
                btn = [[InlineKeyboardButton("SUPPORT", url="https://t.me/+E90oYz68k-gxMmY0")]]
                await b_sts.edit_text(
                    f"Broadcast in progress...\n\nTotal Users: {total_users}\nCompleted: {done}/{total_users}\nSuccess: {success}",
                    reply_markup=InlineKeyboardMarkup(btn)
                )
        time_taken = get_readable_time(time.time() - start_time)
        await b_sts.edit_text(f"Broadcast completed in {time_taken}\n\nTotal Users: {total_users}\nSuccess: {success}\nFailed: {failed}")

@bot.on_callback_query(filters.regex("^(about|help|mysteryknull|gotohome)$"))
@new_task
async def set_cb(client, query: CallbackQuery):
    data = query.data
    if query.data == "mysteryknull":
        await query.answer("Admins Only !!!", show_alert=True)  
    elif data == "about":
        await query.message.edit_text(
            text=script.ABOUT_TXT,
            reply_markup=InlineKeyboardMarkup([
        [InlineKeyboardButton("DEVELOPER", url="https://t.me/MysteryDemon"), InlineKeyboardButton("BACK", callback_data="gotohome")]]))
    elif data == "help":
        await query.message.edit_text(
            text=script.HELP_TXT,
            reply_markup=InlineKeyboardMarkup([
        [InlineKeyboardButton("REPORT BUGS", url="https://t.me/velsvalt"), InlineKeyboardButton("BACK", callback_data="gotohome")]]))
    elif data == "gotohome":
        await query.message.edit_text(
            text=Var.START_MSG.format(
            uptime=get_readable_time(time.time() - StartTime), 
            version=__version__,
            first_name=query.from_user.first_name,
            last_name=query.from_user.last_name,
            mention=query.from_user.mention, 
            user_id=query.from_user.id),
            reply_markup=InlineKeyboardMarkup(await generate_buttons()))
        
@bot.on_message(filters.regex(r"https?://\S+") & ~filters.command(["folder", "start", "log", "status", "broadcast", "pin_broadcast", "setcookie", "removecookie", "cookiestatus"]))
@new_task
async def download_handler(_, message: Message):
    url = message.text.strip()
    parsed_url = urlparse(url)
    domain = parsed_url.netloc.lower()
    if domain.startswith('www.'):
        domain = domain[4:]

    waiting_msg = await message.reply("<b>Added Link To Queue</b>")
    async with download_lock:
        try:
            if domain in VALID_DOMAINS:
                if not resolver.is_supported(url):
                    await waiting_msg.delete()
                    await message.reply("❌ Unsupported URL")
                    return

                await waiting_msg.edit_text("<b><i>Processing...</b></i>")
                await waiting_msg.delete()

                # Get user's cookie (personal or default)
                user_cookie = await get_user_cookie(message.from_user.id)

                # Use resolver with cookies if available
                if user_cookie:
                    try:
                        user_resolver = TrueLinkResolverWithCookies(cookies={"ndus": user_cookie})
                        result = await user_resolver.resolve(url)
                    except Exception as cookie_error:
                        # Cookie failed, fall back to free speeds
                        LOGS.warning(f"Cookie authentication failed for user {message.from_user.id}, falling back to free speeds: {cookie_error}")
                        result = await resolver.resolve(url)
                else:
                    result = await resolver.resolve(url)

                if hasattr(result, "contents") and isinstance(result.contents, list):
                    await waiting_msg.delete()
                    await message.reply("Use /folder to download folder links")
                    return
                direct_url = getattr(result, "url", None)
                filename = getattr(result, "filename", None)
                if not filename:
                    filename = os.path.basename(parsed_url.path) or "output.file"
                headers = getattr(result, "headers", None)
                if direct_url:
                    output_path = os.path.abspath(os.path.join(Var.DOWNLOAD_DIR, filename))
                    download = add_download(direct_url, output_path, headers)
                    await handle_download_and_send(message, download, message.from_user.id, LOGS)
                else:
                    await message.reply("⚠️ Failed to extract direct URL from TeraBox TrueLink.")
            else:
                await waiting_msg.edit_text("<b><i>Processing...</b></i>")
                await waiting_msg.delete()
                filename = os.path.basename(parsed_url.path) or "output.file"
                output_path = os.path.abspath(os.path.join(Var.DOWNLOAD_DIR, filename))
                download = add_download(url, output_path, None)
                await handle_download_and_send(message, download, message.from_user.id, LOGS)
        except Exception as e:
            LOGS.exception(f"❌ Error processing {url}: {e}")
            await message.reply(f"❌ Error: {e}")
        finally:
            await waiting_msg.delete()

@bot.on_message(filters.regex(r"^/c_[a-fA-F0-9]+$"))
@new_task
async def cancel_download(client, message):
    cmd = message.text.strip()
    download_id = cmd[3:]
    download_data = active_downloads.get(download_id)
    if download_data:
        download = download_data.get("download")
        status_message = download_data.get("status_message")
        try:
            download.remove(force=True)
            cancel_message = await message.reply("🛑 Download canceled!")
            await cancel_message.delete()
            if status_message:
                try:
                    await status_message.delete()
                except Exception as e:
                    await message.reply(f"⚠️ Failed to delete status message: {e}")
        except Exception as e:
            await message.reply(f"<b>❌ Failed to cancel: {e}</b>")
        del active_downloads[download_id]
    else:
        await message.reply("<b>❌ No active download with this ID.</b>")

@bot.on_message(command('folder') & filters.private)
@new_task
async def folder_command_handler(client, message: Message):
    match = re.search(r'https?://\S+', message.text)
    if not match:
        return await message.reply("❌ No valid URL found. Usage: /folder <folder_link>")
    folder_link = match.group(0).strip()
    user_id = message.from_user.id
    from urllib.parse import urlparse
    parsed_url = urlparse(folder_link)
    domain = parsed_url.netloc.lower()
    if domain.startswith('www.'):
        domain = domain[4:]
    if domain not in VALID_DOMAINS:
        return await message.reply("❌ Only links from terabox are accepted.")
    if not resolver.is_supported(folder_link):
        return await message.reply("<b>❌ Unsupported folder link.</b>")
    waiting_msg = await message.reply("<b>Added Link To Queue</b>")
    await folder_processing_lock.acquire()
    try:
        await waiting_msg.edit("<b><i>Processing...</b></i>")

        # Get user's cookie (personal or default)
        user_cookie = await get_user_cookie(user_id)

        # Use resolver with cookies if available
        if user_cookie:
            try:
                user_resolver = TrueLinkResolverWithCookies(cookies={"ndus": user_cookie})
                result = await user_resolver.resolve(folder_link)
            except Exception as cookie_error:
                # Cookie failed, fall back to free speeds
                LOGS.warning(f"Cookie authentication failed for user {user_id}, falling back to free speeds: {cookie_error}")
                result = await resolver.resolve(folder_link)
        else:
            result = await resolver.resolve(folder_link)
    except Exception as e:
        folder_processing_lock.release()
        await waiting_msg.delete()
        return await message.reply(f"<b>❌ Failed to resolve link: {e}</b>")
    if not hasattr(result, "contents") or not isinstance(result.contents, list) or not result.contents:
        folder_processing_lock.release()
        await waiting_msg.delete()
        return await message.reply("<b>❌ No files found in this folder.</b>")
    files = result.contents
    user_folder_selections[user_id] = {
        "files": files,
        "selected": set(),
        "message_id": None,
        "folder_link": folder_link,
        "page": 0,
        "lock": folder_processing_lock 
    }
    await waiting_msg.delete()
    await send_file_selection_ui(client, message, files, user_id)

async def send_file_selection_ui(client, message, files, user_id):
    user_folder_selections[user_id]["page"] = 0 
    await update_file_selection_ui(client, message, user_id)

@bot.on_callback_query()
@new_task
async def file_selection_callback_handler(client, query: CallbackQuery):
    user_id = query.from_user.id
    if user_id not in user_folder_selections:
        await query.answer("No active selection found.", show_alert=True)
        return

    data = query.data
    state = user_folder_selections[user_id]
    files = state["files"]
    selected = state["selected"]
    page = state.get("page", 0)
    total_pages = (len(files) - 1) // BUTTONS_PER_PAGE + 1
    if data == "select_all":
        selected.clear()
        selected.update(range(len(files)))
    elif data == "cancel":
        await query.edit_message_text("❌.")
        await cleanup_selection_state(user_id)
        return
    elif data == "next_page":
        if page < total_pages - 1:
            state["page"] = page + 1
    elif data == "prev_page":
        if page > 0:
            state["page"] = page - 1
    elif data.startswith("select_"):
        idx_str = data.split("_", 1)[1]
        if idx_str.isdigit():
            idx = int(idx_str)
            if 0 <= idx < len(files):
                if idx in selected:
                    selected.remove(idx)
                else:
                    selected.add(idx)
            else:
                await query.answer("Invalid file index.", show_alert=True)
                return
        else:
            await query.answer("Invalid selection.", show_alert=True)
            return
    elif data == "done":
        if not selected:
            await query.answer("Select at least one file.", show_alert=True)
            return
        await query.answer("Starting downloads...", show_alert=False)
        try:
            await query.message.delete()
        except Exception as e:
            print(f"Failed to delete selection UI: {e}")
        await download_selected_files_sequentially(client, query.message, state, user_id)
        await cleanup_selection_state(user_id)
        lock = state.get("lock")
        if lock:
            lock.release()
        return
    else:
        await query.answer("Unknown action.", show_alert=True)
        return
        
    page = state.get("page", 0)
    start_idx = page * BUTTONS_PER_PAGE
    end_idx = min(start_idx + BUTTONS_PER_PAGE, len(files))
    new_buttons = []
    for idx in range(start_idx, end_idx):
        file = files[idx]
        fname = getattr(file, "filename", f"File {idx + 1}")
        sel_mark = "📌 " if idx in selected else ""
        new_buttons.append([InlineKeyboardButton(f"{sel_mark}{fname}", callback_data=f"select_{idx}")])
    nav_buttons = []
    if page > 0:
        nav_buttons.append(InlineKeyboardButton("<< 𝖯𝗋𝖾𝗏", callback_data="prev_page"))
    if page < total_pages - 1:
        nav_buttons.append(InlineKeyboardButton("𝖭𝖾𝗑𝗍 >>", callback_data="next_page"))
    action_buttons = [
        InlineKeyboardButton("𝖲𝖾𝗅𝖾𝖼𝗍 𝖠𝗅𝗅 📌", callback_data="select_all"),
        InlineKeyboardButton("𝖣𝗈𝗇𝖾 ✅", callback_data="done"),
        InlineKeyboardButton("𝖢𝖺𝗇𝖼𝖾𝗅 ✘", callback_data="cancel")
    ]
    if nav_buttons:
        new_buttons.append(nav_buttons)
    new_buttons.append(action_buttons)
    try:
        await query.edit_message_reply_markup(InlineKeyboardMarkup(new_buttons))
    except Exception as e:
        print(f"Failed to update selection UI: {e}")

async def cleanup_selection_state(user_id):
    if user_id in user_folder_selections:
        del user_folder_selections[user_id]

async def update_file_selection_ui(client, message, user_id):
    state = user_folder_selections[user_id]
    files = state["files"]
    selected = state["selected"]
    page = state.get("page", 0)
    total_pages = (len(files) - 1) // BUTTONS_PER_PAGE + 1
    start_idx = page * BUTTONS_PER_PAGE
    end_idx = min(start_idx + BUTTONS_PER_PAGE, len(files))
    new_buttons = []
    for idx in range(start_idx, end_idx):
        file = files[idx]
        fname = getattr(file, "filename", f"File {idx + 1}")
        sel_mark = "📌 " if idx in selected else ""
        new_buttons.append([InlineKeyboardButton(f"{sel_mark}{fname}", callback_data=f"select_{idx}")])
    nav_buttons = []
    if page > 0:
        nav_buttons.append(InlineKeyboardButton("<< 𝖯𝗋𝖾𝗏", callback_data="prev_page"))
    if page < total_pages - 1:
        nav_buttons.append(InlineKeyboardButton("𝖭𝖾𝗑𝗍 >>", callback_data="next_page"))
    action_buttons = [
        InlineKeyboardButton("𝖲𝖾𝗅𝖾𝖼𝗍 𝖠𝗅𝗅 📌", callback_data="select_all"),
        InlineKeyboardButton("𝖣𝗈𝗇𝖾 ✅", callback_data="done"),
        InlineKeyboardButton("𝖢𝖺𝗇𝖼𝖾𝗅 ✘", callback_data="cancel")
    ]
    if nav_buttons:
        new_buttons.append(nav_buttons)
    new_buttons.append(action_buttons)
    try:
        sent = await message.reply("<b>Select files to download:</b>", reply_markup=InlineKeyboardMarkup(new_buttons))
        state["selection_message"] = sent
        if selection_message:
            try:
                await selection_message.delete()
            except Exception as e:
                print(f"Failed to send selection UI: {e}")
    except Exception as e:
        print(f"Failed to update selection UI: {e}")
        
async def download_selected_files_sequentially(client, message, state, user_id):
    files = state["files"]
    selected = sorted(list(state["selected"]))
    folder_link = state["folder_link"]
    for idx in selected:
        file = files[idx]
        fname = getattr(file, "filename", f"File_{idx+1}")
        direct_url = getattr(file, "url", None)
        headers = getattr(file, "headers", None)
        if not direct_url:
            await client.send_message(user_id, f"<b>❌ Could not get direct URL for {fname}. Skipping.</b>")
            continue
        output_path = os.path.abspath(os.path.join(Var.DOWNLOAD_DIR, fname))
        try:
            download = add_download(direct_url, output_path, headers)
            await handle_download_and_send(message, download, user_id, LOGS)
        except Exception as e:
            await client.send_message(user_id, f"<b>❌ Error downloading {fname}: {e}</b>")
    selection_message = state.get("selection_message")
    if selection_message:
        try:
            await selection_message.delete()
        except Exception as e:
            print(f"Failed to delete selection message: {e}")
    task_msg = await client.send_message(user_id, "<b>✅ Task Complete.</b>")
    await task_msg.delete(3)

@bot.on_message(command('setcookie') & filters.private)
@new_task
async def setcookie_command(client, message: Message):
    """
    Set user's TeraBox premium cookie for faster downloads.
    Usage: /setcookie <ndus_cookie_value>
    """
    try:
        # Parse command to extract cookie value
        parts = message.text.split(maxsplit=1)
        if len(parts) < 2:
            await message.reply(
                "<b>Usage:</b> /setcookie <your_ndus_cookie>\n\n"
                "<b>How to get your cookie:</b>\n"
                "1. Login to terabox.com with premium account\n"
                "2. Install Cookie Editor extension\n"
                "3. Copy the 'ndus' cookie value\n"
                "4. Send: /setcookie <paste_value_here>"
            )
            return

        cookie_value = parts[1].strip()

        # Validate cookie is not empty
        if not cookie_value:
            await message.reply("❌ Cookie value cannot be empty. Please provide a valid ndus cookie.")
            return

        # Delete user's message for security (contains sensitive cookie)
        try:
            await message.delete()
        except Exception as del_error:
            LOGS.warning(f"Could not delete cookie message: {del_error}")

        # Send processing message
        processing_msg = await client.send_message(
            message.chat.id,
            "🔄 Testing your cookie..."
        )

        # Validate cookie
        is_valid = await validate_terabox_cookie(cookie_value)
        if not is_valid:
            await processing_msg.edit_text(
                "❌ Invalid cookie. Please check your ndus cookie value and try again.\n\n"
                "Make sure you copied the complete 'ndus' cookie value from terabox.com"
            )
            return

        # Save to database
        try:
            await db.set_terabox_cookie(message.from_user.id, cookie_value)
            await processing_msg.edit_text(
                "✅ <b>Premium cookie saved!</b>\n\n"
                "Your downloads will now use premium speeds.\n"
                "Use /cookiestatus to check your cookie status."
            )
        except Exception as db_error:
            LOGS.error(f"Database error saving cookie: {db_error}")
            await processing_msg.edit_text(
                "❌ Failed to save cookie. Please try again later."
            )

    except Exception as e:
        LOGS.error(f"Error in setcookie command: {e}")
        await message.reply(f"❌ Error: {e}")

@bot.on_message(command('removecookie') & filters.private)
@new_task
async def removecookie_command(client, message: Message):
    """
    Remove user's TeraBox premium cookie.
    Usage: /removecookie
    """
    try:
        user_id = message.from_user.id

        # Check if user has a cookie set
        user_cookie = await db.get_terabox_cookie(user_id)
        if not user_cookie:
            await message.reply("You don't have a premium cookie set.")
            return

        # Remove from database
        try:
            await db.remove_terabox_cookie(user_id)

            # Determine fallback message
            if Var.TERABOX_COOKIE:
                fallback_msg = "default premium speeds"
            else:
                fallback_msg = "free speeds"

            await message.reply(
                f"✅ <b>Premium cookie removed.</b>\n\n"
                f"Downloads will now use {fallback_msg}."
            )
        except Exception as db_error:
            LOGS.error(f"Database error removing cookie: {db_error}")
            await message.reply("❌ Failed to remove cookie. Please try again.")

    except Exception as e:
        LOGS.error(f"Error in removecookie command: {e}")
        await message.reply(f"❌ Error: {e}")

@bot.on_message(command('cookiestatus') & filters.private)
@new_task
async def cookiestatus_command(client, message: Message):
    """
    Check user's TeraBox cookie status.
    Usage: /cookiestatus
    """
    try:
        user_id = message.from_user.id

        # Query user's cookie
        user_cookie = await db.get_terabox_cookie(user_id)

        # Check admin default cookie
        admin_cookie_exists = bool(Var.TERABOX_COOKIE)

        # Build status message
        status_msg = "<b>🍪 Cookie Status</b>\n\n"

        # User cookie section
        if user_cookie:
            last_chars = user_cookie[-10:] if len(user_cookie) >= 10 else user_cookie
            status_msg += f"<b>Your Cookie:</b> ✅ Set (Last 10 chars: ...{last_chars})\n"
        else:
            status_msg += "<b>Your Cookie:</b> ❌ Not set\n"

        # Admin cookie section
        if admin_cookie_exists:
            status_msg += "<b>Default Cookie:</b> ✅ Available\n"
        else:
            status_msg += "<b>Default Cookie:</b> ❌ Not set\n"

        # Active cookie section
        status_msg += "\n<b>Active Cookie:</b> "
        if user_cookie:
            status_msg += "Your personal cookie"
        elif admin_cookie_exists:
            status_msg += "Default bot cookie"
        else:
            status_msg += "None (using free speeds)"

        # Add help footer
        status_msg += "\n\n<i>Use /setcookie to add your premium cookie</i>"

        await message.reply(status_msg)

    except Exception as e:
        LOGS.error(f"Error in cookiestatus command: {e}")
        await message.reply("❌ Could not retrieve cookie status.")
