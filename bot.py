from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes,
    ConversationHandler, CallbackQueryHandler
)
import logging
from datetime import datetime
from database import Database
import re

# Константы для состояний ConversationHandler
ASKING_DISH_NAME, CONFIRM_DUPLICATE, ASKING_WEIGHT, ASKING_MOOD = range(4)

logger = logging.getLogger(__name__)

class FoodMoodBot:
    def __init__(self, token: str, db: Database):
        self.application = ApplicationBuilder().token(token).build()
        self.db = db
        self.setup_handlers()

    def setup_handlers(self):
        # Команды
        self.application.add_handler(CommandHandler("start", self.start))
        self.application.add_handler(CommandHandler("help", self.help))
        self.application.add_handler(CommandHandler("day", self.day))

        # ConversationHandler для фото -> название
        conv_handler_photo = ConversationHandler(
            entry_points=[MessageHandler(filters.PHOTO, self.handle_photo)],
            states={
                ASKING_DISH_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_dish_name)],
                CONFIRM_DUPLICATE: [CallbackQueryHandler(self.handle_duplicate_response)]
            },
            fallbacks=[CommandHandler('cancel', self.cancel)],
        )

        # ConversationHandler для текст -> вес
        conv_handler_text = ConversationHandler(
            entry_points=[MessageHandler(filters.TEXT & ~filters.COMMAND & ~filters.Regex(r'^/.*'), self.handle_text_dish)],
            states={
                ASKING_WEIGHT: [MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_weight)],
            },
            fallbacks=[CommandHandler('cancel', self.cancel)],
        )

        # ConversationHandler для /mood
        conv_handler_mood = ConversationHandler(
            entry_points=[CommandHandler("mood", self.mood)],
            states={
                ASKING_MOOD: [MessageHandler(filters.TEXT & filters.Regex(r'^\d+$'), self.handle_mood_response)],
            },
            fallbacks=[CommandHandler('cancel', self.cancel)],
        )

        # Добавляем обработчики в приложение
        self.application.add_handler(conv_handler_photo)
        self.application.add_handler(conv_handler_text)
        self.application.add_handler(conv_handler_mood)

        # Обработка других команд (например, /day)
        # ... (остальные обработчики)

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "Привет! Я бот для учета питания и настроения. Отправьте фото еды или используйте команды /help, /mood, /day."
        )

    async def help(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        help_text = (
            "Отправьте фото — я спрошу название блюда и запишу в таблицу.\n"
            "Команда /mood — отправить самочувствие за день.\n"
            "Команда /day — посмотреть записи за сегодня."
        )
        await update.message.reply_text(help_text)

    async def day(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        today_date = datetime.now().strftime("%Y-%m-%d")
        all_records = self.db.get_all_records()

        today_records = []
        for row in all_records:
            if len(row) >= 4 and row[0].startswith(today_date) and (row[1] == str(user.id) or (user.username and row[2] == user.username)):
                # Предполагаем формат: timestamp, user_id, username, dish_name, photo_url, weight, source, mood
                time_str = row[0].split(" ")[1] if len(row[0].split(" ")) > 1 else row[0] # HH:MM:SS или YYYY-MM-DD
                if row[3]: # dish_name
                    weight_str = f" ({row[5]}г)" if len(row) > 5 and row[5] else ""
                    today_records.append(f"{time_str} — {row[3]}{weight_str}")
                elif len(row) > 7 and row[7]: # mood
                    today_records.append(f"{time_str} — mood: {row[7]}/10")

        if today_records:
            response = "\n".join([f"{i+1}) {record}" for i, record in enumerate(today_records)])
        else:
            response = "Сегодня записей нет."

        await update.message.reply_text(response)

    async def mood(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text("Как самочувствие сегодня по шкале от 1 до 10?")
        return ASKING_MOOD

    async def handle_mood_response(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        message_text = update.message.text
        try:
            mood_value = int(message_text)
            if 1 <= mood_value <= 10:
                user = update.effective_user
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                # Вызываем метод для записи настроения
                self.db.append_mood_record(timestamp, user.id, user.username or user.first_name, mood_value)
                await update.message.reply_text(f"Самочувствие {mood_value}/10 записано!")
                # Очищаем контекст и завершаем разговор
                context.user_data.clear()
                return ConversationHandler.END
            else:
                await update.message.reply_text("Пожалуйста, введите число от 1 до 10.")
        except ValueError:
            await update.message.reply_text("Пожалуйста, введите число от 1 до 10.")

    async def handle_photo(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        photo = update.message.photo[-1]  # Берем фото с наибольшим разрешением
        file_id = photo.file_id
        file_unique_id = photo.file_unique_id

        # Проверка на дубликат
        existing_unique_ids = self.db.get_photo_unique_ids()
        if file_unique_id in existing_unique_ids:
            keyboard = [
                [InlineKeyboardButton("Да", callback_data=f"dup_yes_{file_id}"),
                 InlineKeyboardButton("Нет", callback_data=f"dup_no_{file_id}")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await update.message.reply_text("Это фото уже есть в базе. Добавить повторно?", reply_markup=reply_markup)
            # Сохраняем file_id в контексте для дальнейшего использования
            context.user_data['pending_photo_file_id'] = file_id
            return CONFIRM_DUPLICATE
        else:
            # Если не дубликат, просто спрашиваем название
            await update.message.reply_text("Какое это блюдо? Напиши название.")
            context.user_data['pending_photo_file_id'] = file_id
            return ASKING_DISH_NAME

    async def handle_duplicate_response(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        query = update.callback_query
        await query.answer()

        user_data = context.user_data
        pending_photo_file_id = user_data.get('pending_photo_file_id')
        if not pending_photo_file_id:
            await query.edit_message_text("Ошибка: информация о фото устарела.")
            return ConversationHandler.END

        if query.data.startswith("dup_yes_"):
            # Пользователь согласен, спрашиваем название
            await query.edit_message_text("Какое это блюдо? Напиши название.")
            return ASKING_DISH_NAME
        elif query.data.startswith("dup_no_"):
            # Пользователь отказался
            await query.edit_message_text("Фото не добавлено.")
            return ConversationHandler.END

    async def handle_dish_name(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        dish_name = update.message.text
        file_id = context.user_data.get('pending_photo_file_id')

        if not file_id:
            await update.message.reply_text("Ошибка: информация о фото устарела.")
            return ConversationHandler.END

        # Получаем URL фото
        try:
            file = await context.bot.get_file(file_id)
            photo_url = file.file_path
        except Exception as e:
            logger.error(f"Ошибка получения URL фото: {e}")
            photo_url = "" # Или можно сохранить file_id

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.db.append_dish_record(timestamp, user.id, user.username or user.first_name, dish_name, photo_url, "photo")

        await update.message.reply_text(f"Блюдо '{dish_name}' добавлено!")
        context.user_data.clear() # Очищаем контекст пользователя
        return ConversationHandler.END

    async def handle_text_dish(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        dish_name = update.message.text
        # Сохраняем блюдо в контексте
        context.user_data['pending_dish_name'] = dish_name
        await update.message.reply_text("Сколько грамм/порция?")
        return ASKING_WEIGHT

    async def handle_weight(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        weight = update.message.text
        dish_name = context.user_data.get('pending_dish_name')

        if not dish_name:
            await update.message.reply_text("Ошибка: информация о блюде устарела.")
            return ConversationHandler.END

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.db.append_text_record(timestamp, user.id, user.username or user.first_name, dish_name, weight)

        await update.message.reply_text(f"Блюдо '{dish_name}' (вес: {weight}г) добавлено из текста!")
        context.user_data.clear()
        return ConversationHandler.END

    async def cancel(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        await update.message.reply_text("Операция отменена.")
        context.user_data.clear()
        return ConversationHandler.END

    def run(self):
        self.application.run_polling()

