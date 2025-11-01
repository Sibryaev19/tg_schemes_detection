import os

"""
    Тут все параметры указаны по умолчанию и их менять не нужно. Кроме GIGA_API_KEY и DB_PASSWORD
"""

# файл логирования
PARSER_LOG_FILE_PATH = os.path.join(os.path.dirname(__file__), "logs", "app.log")

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

# Твой api ключ - ОБЯЗАТЕЛЬНО В КАВЫЧКАХ!
GIGA_API_KEY = "MDE5YTMwNTktYzkzMS03OGRmLWJjZTYtZmE4ZmE5NWVlOTc0OjkzOTUzMmM5LWEwM2ItNDgwYS1iNDUyLWJkNTE3NWI5YTA0OA=="
# если true - гигачат проверяет, иначе нет
IS_GIGACHAT_CHECK = False
# если параметр включет, то записывает время проверки и при повторной проверке не берёт более ранние посты
# (чтобы не брали одно и то же по несколько раз)
CHECK_DTTM_LAST_SEARCH = True

# подключение к postgres - ДЛЯ DOCKER ИСПОЛЬЗУЕМ 'postgres' вместо 'localhost'
DB_NAME = os.getenv("DB_NAME", "telegram_posts")
DB_USERNAME = os.getenv("DB_USERNAME", "user")           # Изменяем на 'user'
DB_PASSWORD = os.getenv("DB_PASSWORD", "password")       # Изменяем пароль
DB_HOST = os.getenv("DB_HOST", "postgres")
DB_PORT = os.getenv("DB_PORT", "5432")
