import asyncio
import logging

from local_db.database import DBImitation
from logger_config import setup_logger
from parser import TgParser
from task_manager import TaskManager
from gigachat_module import FraudClassifier
from emailSender import EmailSender

from config import PARSER_LOG_FILE_PATH, LOG_LEVEL, CHECK_DTTM_LAST_SEARCH
from config import GIGA_API_KEY, IS_GIGACHAT_CHECK
from config import DB_NAME, DB_USERNAME, DB_PASSWORD, DB_HOST, DB_PORT
from config import IS_SEND_EMAIL, EMAIL_LOGIN, EMAIL_PASSWORD

setup_logger("tg_app", PARSER_LOG_FILE_PATH, LOG_LEVEL)

async def main():

    DB = DBImitation(
        dbname=DB_NAME,
        user=DB_USERNAME,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT
    )

    DB.create_database()
    DB.create_table()

    is_connected = DB.connect()

    if not is_connected:
        exit(-11)
    await asyncio.sleep(1)

    keywords = DB.get_key_words()
    last_dttm = DB.get_last_check_dtime() if CHECK_DTTM_LAST_SEARCH else '1970-01-01 00:00:00'

    parser = TgParser(keywords, last_dttm)
    giga_module = FraudClassifier(
        GIGA_API_KEY,
        imitation=not IS_GIGACHAT_CHECK
    )
    giga_module.connect()

    email_sender = EmailSender(
        smtp_server="smtp.mail.ru",
        smtp_port=587,
        login=EMAIL_LOGIN,
        password=EMAIL_PASSWORD,
        imitation=not IS_SEND_EMAIL
    )
    is_connected = email_sender.connect()

    task_manager = TaskManager(
        DB,
        parser,
        giga_module,
        email_sender,
        max_posts_from_channel=40
    )

    await task_manager.start()


if __name__ == "__main__":
    asyncio.run(main())
