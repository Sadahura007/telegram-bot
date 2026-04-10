from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
import logging
import asyncio
import os

# Настройка логирования
logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(message)s",
    level=logging.INFO
)

# 🔑 ТОКЕН (берём из переменных окружения для безопасности)
BOT_TOKEN = os.getenv("BOT_TOKEN", "8583946450:AAH4igLRsNXHmqfWLp4wHplkYgurK-4Dq4k")

# 👥 Список пользователей
TEST_USERS = ["gogvas", "Sadahura"]

MAX_MENTIONS = 10
DELAY = 2

# Inline меню
def get_inline_menu():
    keyboard = [
        [InlineKeyboardButton("📢 Отметить всех", callback_data="all")],
        [InlineKeyboardButton("ℹ️ Помощь", callback_data="help")],
        [InlineKeyboardButton("👥 Список", callback_data="list")]
    ]
    return InlineKeyboardMarkup(keyboard)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎓 Бот готов! Выберите действие:",
        reply_markup=get_inline_menu()
    )

async def all_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not TEST_USERS:
        await update.message.reply_text("⚠️ Список пуст")
        return
    
    chat_id = update.effective_chat.id
    
    chunks = [TEST_USERS[i:i+MAX_MENTIONS] for i in range(0, len(TEST_USERS), MAX_MENTIONS)]
    
    for idx, chunk in enumerate(chunks, 1):
        mentions = " ".join(f"@{u}" for u in chunk)
        text = f"📢 Пакет {idx}/{len(chunks)}:\n{mentions}"
        
        try:
            await context.bot.send_message(chat_id=chat_id, text=text)
            logging.info(f"✅ Отправлено в чат {chat_id}")
        except Exception as e:
            logging.error(f"❌ Ошибка: {e}")
        
        if idx < len(chunks):
            await asyncio.sleep(DELAY)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📋 Доступные команды:\n/all - отметить всех\n/start - показать меню",
        reply_markup=get_inline_menu()
    )

async def user_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    users_text = "👥 Список:\n\n"
    for i, user in enumerate(TEST_USERS, 1):
        users_text += f"{i}. @{user}\n"
    
    await update.message.reply_text(users_text, reply_markup=get_inline_menu())

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    if query.data == "all":
        await all_command(update, context)
    elif query.data == "help":
        await help_command(update, context)
    elif query.data == "list":
        await user_list(update, context)

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("all", all_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CallbackQueryHandler(button_callback))
    
    logging.info("🚀 Бот запущен...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()