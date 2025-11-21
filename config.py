import os

"""
    Тут все параметры указаны по умолчанию и их менять не нужно. Кроме GIGA_API_KEY, DB_PASSWORD и IS_SEND_EMAIL
"""

# файл логирования
PARSER_LOG_FILE_PATH = os.path.join(os.path.dirname(__file__), "logs", "app.log")

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

# Твой api ключ - ОБЯЗАТЕЛЬНО В КАВЫЧКАХ!
GIGA_API_KEY = ""
# если true - гигачат проверяет, иначе нет
IS_GIGACHAT_CHECK = False

# если параметр включет, то записывает время проверки и при повторной проверке не берёт более ранние посты
# (чтобы не брали одно и то же по несколько раз)
CHECK_DTTM_LAST_SEARCH = True

DB_NAME = os.getenv("DB_NAME", "telegram_posts")
DB_USERNAME = os.getenv("DB_USERNAME", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "999111")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")

IS_SEND_EMAIL = True
EMAIL_LOGIN = "yegor.sibryayev@mail.ru"
EMAIL_PASSWORD = "01fOsSgM8Ri9nVc8M7W2"
