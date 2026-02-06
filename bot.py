import sqlite3
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Updater, MessageHandler, Filters
import os
BOT_TOKEN = "os.getenv("BOT_TOKEN")"

FILE_CHANNEL = "@S59movies"

FORCE_CHANNELS = ["@S59movies", "@Updates_59"]

# ===== DATABASE =====

conn = sqlite3.connect("files.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS files(
file_name TEXT,
message_id INTEGER
)
""")
conn.commit()

# ===== CHECK FORCE JOIN =====

def not_joined_channels(bot, user_id):
    not_joined = []

    for channel in FORCE_CHANNELS:
        try:
            member = bot.get_chat_member(channel, user_id)
            if member.status not in ["member", "administrator", "creator"]:
                not_joined.append(channel)
        except:
            not_joined.append(channel)

    return not_joined

# ===== SAVE NEW FILES =====

def save_new_files(update, context):

    message = update.channel_post
    if not message:
        return

    file_name = None

    if message.document:
        file_name = message.document.file_name.lower()

    elif message.photo and message.caption:
        file_name = message.caption.lower()

    if file_name:
        cursor.execute(
            "INSERT INTO files VALUES (?,?)",
            (file_name, message.message_id)
        )
        conn.commit()

        print("Saved:", file_name)

# ===== SEARCH =====

def auto_reply(update, context):

    user = update.message.from_user

    # ----- Force Join -----
    missing = not_joined_channels(context.bot, user.id)

    if missing:

        keyboard = []
        for ch in missing:
            keyboard.append(
                [InlineKeyboardButton(f"Join {ch}", url=f"https://t.me/{ch[1:]}")]
            )

        update.message.reply_text(
            "🔒 Access Restricted\n\n"
            "Please join all required channels to continue.",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return

    query = update.message.text.lower()

    cursor.execute(
        "SELECT * FROM files WHERE file_name LIKE ?",
        ('%' + query + '%',)
    )

    result = cursor.fetchone()

    if result:

        file_name, msg_id = result
        link = f"https://t.me/{FILE_CHANNEL[1:]}/{msg_id}"

        keyboard = [[
            InlineKeyboardButton("📥 Get File", url=link)
        ]]

        update.message.reply_text(
            "✅ File Located Successfully\n\n"
            "Click the button below to access your file.",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    else:
        update.message.reply_text(
            "⚠️ The requested file is currently unavailable.\n\n"
            "Your request has been forwarded to @admin.\n\n"
            "📢 Updates will be posted in @Updates_59.\n\n"
            "Thank you for your patience."
        )

# ===== MAIN =====

updater = Updater(BOT_TOKEN, use_context=True)
dispatcher = updater.dispatcher

dispatcher.add_handler(MessageHandler(Filters.text, auto_reply))
dispatcher.add_handler(MessageHandler(Filters.all, save_new_files))

print("Ultimate Bot Running...")
updater.start_polling()
updater.idle()