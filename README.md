# Бот для учета питания и настроения

Этот бот позволяет отправлять фото еды и текстовые названия блюд, а также отмечать настроение, сохраняя всё в Google-таблицу.

## Установка

1.  Клонируйте репозиторий.
2.  Создайте виртуальное окружение (рекомендуется):
    ```bash
    python -m venv venv
    source venv/bin/activate  # Linux/Mac
    # или
    venv\Scripts\activate     # Windows
    ```
3.  Установите зависимости:
    ```bash
    pip install -r requirements.txt
    ```
4.  Настройте Google API:
    *   Создайте проект в [Google Cloud Console](https://console.cloud.google.com/).
    *   Включите API Google Sheets API и Google Drive API.
    *   Создайте сервисный аккаунт.
    *   Скачайте JSON-файл с ключами.
    *   Поделитесь доступом к вашей Google-таблице с email сервисного аккаунта (вида `your-service-account@your-project.iam.gserviceaccount.com`).
5.  Настройте Telegram-бота:
    *   Обратитесь к [@BotFather](https://t.me/BotFather) в Telegram.
    *   Создайте нового бота и получите токен.
6.  Настройте конфигурацию:
    *   Создайте файл `env_vars` в корне проекта.
    *   Добавьте следующие строки, заменив `...` на ваши значения:
        ```
        TELEGRAM_BOT_TOKEN=ваш_токен_бота
        GOOGLE_SHEET_ID=ид_вашей_таблицы
        GOOGLE_CREDENTIALS_FILE=path/to/your/service_account.json
        # GOOGLE_SHEET_NAME=Sheet1 (опционально, если лист не первый)
        ```
7.  Убедитесь, что `config.py` использует `load_dotenv()` и `os.getenv()`.

## Запуск

1.  Убедитесь, что виртуальное окружение активировано.
2.  Запустите бота:
    ```bash
    python main.py
    ```

## Как изменить таблицу

1.  Измените значение `GOOGLE_SHEET_ID` в файле `env_vars`.
2.  Перезапустите бота.

## Как изменить токен бота

1.  Измените значение `TELEGRAM_BOT_TOKEN` в файле `env_vars`.
2.  Перезапустите бота.

## Как перезапустить бота

1.  Остановите выполнение скрипта (`Ctrl+C` в терминале).
2.  Убедитесь, что виртуальное окружение активировано.
3.  Запустите снова: `python main.py`.

## Логи

Логи ошибок и информации выводятся в консоль, где запущен скрипт `main.py`.
