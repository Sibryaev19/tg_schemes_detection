import os

PARSER_LOG_FILE_PATH = os.path.join(os.path.dirname(__file__), "logs", "app.log")
GIGACHAT_LOG_FILE_PATH = os.path.join(os.path.dirname(__file__), "logs", "giga.log")

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

GIGA_API_KEY = ""

CHECK_DTTM_LAST_SEARCH = False
