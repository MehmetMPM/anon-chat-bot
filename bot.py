import os
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes, ConversationHandler
from dotenv import load_dotenv
from db import init_db, save_user, add_to_queue, get_queue, remove_from_queue

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID"))

GENDER, AGE, CITY, PHOTO, LOCATION, MENU = range(6)

init_db()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 خوش اومدی! جنسیتت رو انتخاب کن:", 
        reply_markup=ReplyKeyboardMarkup([["👦 پسر", "👧 دختر"]], one_time_keyboard=True))
    return GENDER

async def gender(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["gender"] = update.message.text
    await update.message.reply_text("🎂 چند سالته؟")
    return AGE

async def age(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["age"] = update.message.text
    await update.message.reply_text("🏙 از کدوم شهر هستی؟")
    return CITY

async def city(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["city"] = update.message.text
    await update.message.reply_text("📸 لطفاً یک عکس پروفایل بفرست.")
    return PHOTO

async def photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["photo"] = update.message.photo[-1].file_id
    await update.message.reply_text("📍 موقعیت مکانی‌ات رو بفرست:", 
        reply_markup=ReplyKeyboardMarkup([[KeyboardButton("ارسال لوکیشن", request_location=True)]], one_time_keyboard=True))
    return LOCATION

async def location(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    location = f"{update.message.location.latitude},{update.message.location.longitude}"
    save_user(user_id, context.user_data["gender"], context.user_data["age"], context.user_data["city"], context.user_data["photo"], location)
    await update.message.reply_text("✅ ثبت شد!\n👇 یکی از گزینه‌ها رو انتخاب کن:", 
        reply_markup=ReplyKeyboardMarkup([
            ["💬 چت ناشناس"], ["👤 پروفایل من"]
        ], resize_keyboard=True))
    return MENU

async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text

    if text == "👤 پروفایل من":
        await update.message.reply_photo(photo=context.user_data["photo"], caption=
            f"👤 جنسیت: {context.user_data['gender']}\n🎂 سن: {context.user_data['age']}\n🏙 شهر: {context.user_data['city']}")

    elif text == "💬 چت ناشناس":
        queue = get_queue()
        if queue:
            partner_id = queue[0]
            remove_from_queue(partner_id)
            await context.bot.send_message(chat_id=partner_id, text="💌 یک نفر بهت وصل شد!")
            await update.message.reply_text("💌 شما به یک نفر وصل شدید!")
        else:
            add_to_queue(user_id)
            await update.message.reply_text("⏳ منتظر اتصال به فرد ناشناس...")

    elif text == "/admin" and user_id == ADMIN_ID:
        await update.message.reply_text("🎛 پنل مدیریت فعال است.")

    else:
        await update.message.reply_text("لطفاً یکی از گزینه‌ها رو انتخاب کن.")
    return MENU

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ مکالمه لغو شد.")
    return ConversationHandler.END

app = ApplicationBuilder().token(BOT_TOKEN).build()

conv_handler = ConversationHandler(
    entry_points=[CommandHandler("start", start)],
    states={
        GENDER: [MessageHandler(filters.TEXT & ~filters.COMMAND, gender)],
        AGE: [MessageHandler(filters.TEXT & ~filters.COMMAND, age)],
        CITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, city)],
        PHOTO: [MessageHandler(filters.PHOTO, photo)],
        LOCATION: [MessageHandler(filters.LOCATION, location)],
        MENU: [MessageHandler(filters.TEXT & ~filters.COMMAND, menu)],
    },
    fallbacks=[CommandHandler("cancel", cancel)],
)

app.add_handler(conv_handler)
app.run_polling()