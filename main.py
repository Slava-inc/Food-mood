import logging
from config import Config
from database import Database
from bot import FoodMoodBot

if __name__ == '__main__':
    # Настройка логирования
    logging.basicConfig(
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        level=logging.INFO
    )
    logger = logging.getLogger(__name__)

    # Валидация конфига
    try:
        Config.validate()
    except ValueError as e:
        logger.error(f"Ошибка конфигурации: {e}")
        exit(1)

    # Инициализация базы данных
    try:
        db = Database(
            credentials_file=Config.GOOGLE_CREDENTIALS_FILE,
            sheet_id=Config.GOOGLE_SHEET_ID,
            sheet_name=Config.GOOGLE_SHEET_NAME
        )
    except Exception as e:
        logger.error(f"Не удалось инициализировать базу данных: {e}")
        exit(1)

    # Инициализация бота
    try:
        bot_instance = FoodMoodBot(token=Config.TELEGRAM_BOT_TOKEN, db=db)
    except Exception as e:
        logger.error(f"Не удалось инициализировать бота: {e}")
        exit(1)

    # Запуск бота
    logger.info("Запуск бота...")
    bot_instance.run()
