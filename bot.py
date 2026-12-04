import os
import secrets
from telegram.ext import Application, CommandHandler, MessageHandler, filters
from telegram.error import TelegramError

TOKEN = os.environ['BOT_TOKEN']
ADMIN_ID = int(os.environ['ADMIN_ID'])
PORT = int(os.getenv('PORT', '10000'))
URL = os.environ['RENDER_EXTERNAL_URL'].rstrip('/')
SECRET = os.getenv('WEBHOOK_SECRET') or secrets.token_hex(32)

async def start(update, context):
    if update.effective_user.id == ADMIN_ID:
        await update.message.reply_text('🔍 Telegram Username Finder\nSend a numeric Telegram User ID.')

async def find_user(update, context):
    if update.effective_user.id != ADMIN_ID:
        return
    try:
        user_id = int(update.message.text.strip())
        if user_id <= 0:
            raise ValueError()
    except ValueError:
        await update.message.reply_text('❌ Enter a valid numeric User ID.')
        return
    try:
        user = await context.bot.get_chat(user_id)
        if user.type != 'private':
            await update.message.reply_text('❌ Not a personal User ID.')
            return
        username = '@' + user.username if user.username else 'Not available'
        await update.message.reply_text(f'🆔 ID: {user.id}\n👤 Name: {user.first_name or "N/A"}\n🔗 Username: {username}')
    except TelegramError:
        await update.message.reply_text('❌ User information unavailable through Telegram API.')

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler('start', start, filters=filters.ChatType.PRIVATE))
    app.add_handler(MessageHandler(filters.ChatType.PRIVATE & filters.TEXT & ~filters.COMMAND, find_user))
    app.run_webhook(listen='0.0.0.0', port=PORT, url_path='telegram', webhook_url=f'{URL}/telegram', secret_token=SECRET)

if __name__ == '__main__':
    main()
