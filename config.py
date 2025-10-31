import os

"""
    Тут все параметры указаны по умолчанию и их менять не нужно. Кроме GIGA_API_KEY и DB_PASSWORD
"""

# файл логирования
PARSER_LOG_FILE_PATH = os.path.join(os.path.dirname(__file__), "logs", "app.log")

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

# Твой api ключ
GIGA_API_KEY = "your_api_key"
# если true - гигачат проверяет, иначе нет
IS_GIGACHAT_CHECK = False
# если параметр включет, то записывает время проверки и при повторной проверке не берёт более ранние посты
# (чтобы не брали одно и то же по несколько раз)
CHECK_DTTM_LAST_SEARCH = True

# подключение к postgres
DB_NAME = "telegram_posts"
DB_USERNAME = "postgres"
DB_PASSWORD = "your_password"
DB_HOST = "localhost"
DB_PORT = "5432"
