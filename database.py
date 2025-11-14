import gspread
from google.oauth2.service_account import Credentials # pip install google-auth
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)

class Database:
    def __init__(self, credentials_file: str, sheet_id: str, sheet_name: str):
        self.credentials_file = credentials_file
        self.sheet_id = sheet_id
        self.sheet_name = sheet_name
        self.client = None
        self.sheet = None
        self._connect()

    def _connect(self):
        """Инициализирует соединение с Google Sheets."""
        try:
            scope = [
                "https://www.googleapis.com/auth/spreadsheets",
                "https://www.googleapis.com/auth/drive"
            ]
            creds = Credentials.from_service_account_file(self.credentials_file, scopes=scope)
            self.client = gspread.authorize(creds)
            self.sheet = self.client.open_by_key(self.sheet_id).worksheet(self.sheet_name)
            logger.info(f"Успешно подключено к Google Sheets: {self.sheet_id}/{self.sheet_name}")
        except Exception as e:
            logger.error(f"Ошибка подключения к Google Sheets: {e}")
            raise

    def get_all_records(self) -> List[List]:
        """Получает все записи из таблицы."""
        try:
            return self.sheet.get_all_values()
        except Exception as e:
            logger.error(f"Ошибка получения данных из таблицы: {e}")
            return []

    def get_photo_unique_ids(self) -> set:
        """Извлекает уникальные ID фото из колонки 'photo_url'."""
        all_data = self.get_all_records()
        # Предполагаем, что photo_url находится в 5-й колонке (индекс 4)
        photo_urls = [row[4] for row in all_data if len(row) > 4 and row[4]]
        # Извлекаем уникальные ID из URL (последняя часть пути)
        unique_ids = {url.split('/')[-1] for url in photo_urls if url}
        return unique_ids
    def append_dish_record(self, timestamp: str, user_id: int, username: str, dish_name: str, photo_url: str, source: str):
        """Добавляет запись о блюде."""
        try:
            # Создаем список из 8 элементов, соответствующих колонкам A-H
            row = [
                timestamp,      # A
                user_id,        # B
                username,       # C
                dish_name,      # D
                photo_url,      # E
                "",             # F (weight - пусто для фото)
                source,         # G
                ""              # H (mood - пусто)
            ]
            self.sheet.append_row(row)
            logger.info(f"Запись о блюде добавлена: {dish_name} для {username}")
        except Exception as e:
            logger.error(f"Ошибка добавления записи о блюде: {e}")

    def append_text_record(self, timestamp: str, user_id: int, username: str, dish_name: str, weight: str):
        """Добавляет запись о блюде из текста."""
        try:
            # Создаем список из 8 элементов, соответствующих колонкам A-H
            row = [
                timestamp,      # A
                user_id,        # B
                username,       # C
                dish_name,      # D
                "",             # E (photo_url - пусто для текста)
                weight,         # F
                "text",         # G
                ""              # H (mood - пусто)
            ]
            self.sheet.append_row(row)
            logger.info(f"Запись о блюде из текста добавлена: {dish_name} для {username}")
        except Exception as e:
            logger.error(f"Ошибка добавления текстовой записи о блюде: {e}")

    def append_mood_record(self, timestamp: str, user_id: int, username: str, mood: int):
        """Добавляет запись о настроении."""
        try:
            # Создаем список из 8 элементов, соответствующих колонкам A-H
            row = [
                timestamp,      # A
                user_id,        # B
                username,       # C
                "",             # D (dish_name - пусто)
                "",             # E (photo_url - пусто)
                "",             # F (weight - пусто)
                "",             # G (source - пусто)
                str(mood)       # H
            ]
            self.sheet.append_row(row)
            logger.info(f"Запись о настроении добавлена: {mood}/10 для {username}")
        except Exception as e:
            logger.error(f"Ошибка добавления записи о настроении: {e}")