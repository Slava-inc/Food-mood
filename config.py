import os
from dotenv import load_dotenv # pip install python-dotenv

load_dotenv(dotenv_path='env_vars')

class Config:
    # Токен вашего Telegram-бота, полученный от @BotFather
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
    
    # ID вашей Google-таблицы (часть URL между /d/ и /edit)
    GOOGLE_SHEET_ID = os.getenv('GOOGLE_SHEET_ID')
    
    # Путь к JSON-файлу с ключами сервисного аккаунта Google
    GOOGLE_CREDENTIALS_FILE = os.getenv('GOOGLE_CREDENTIALS_FILE')
    
    # Название листа в таблице (по умолчанию первый лист, можно указать имя)
    GOOGLE_SHEET_NAME = os.getenv('GOOGLE_SHEET_NAME', 'Sheet1') # или имя листа

    # Проверка обязательных переменных
    @classmethod
    def validate(cls):
        if cls.TELEGRAM_BOT_TOKEN == 'YOUR_BOT_TOKEN_HERE':
            raise ValueError("Пожалуйста, укажите TELEGRAM_BOT_TOKEN в .env или в config.py")
        if cls.GOOGLE_SHEET_ID == 'YOUR_SHEET_ID_HERE':
            raise ValueError("Пожалуйста, укажите GOOGLE_SHEET_ID в .env или в config.py")
        if cls.GOOGLE_CREDENTIALS_FILE == 'path/to/your/service_account.json':
            raise ValueError("Пожалуйста, укажите GOOGLE_CREDENTIALS_FILE в .env или в config.py")
