import asyncio
import logging

from local_db.db_immitation import DB
from logger_config import setup_logger
from parser import TgParser
from task_manager import TaskManager
from gigachat_module import FraudClassifier

from config import PARSER_LOG_FILE_PATH, LOG_LEVEL
from config import GIGA_API_KEY

setup_logger("tg_app", PARSER_LOG_FILE_PATH, LOG_LEVEL)

async def main():
    await DB.connect()
    await asyncio.sleep(0.5)

    keywords = DB.get_key_words()

    parser = TgParser(keywords)
    giga_module = FraudClassifier(
        GIGA_API_KEY,
        imitation=True
    )
    giga_module.connect()
    task_manager = TaskManager(
        DB,
        parser,
        giga_module,
        max_posts_from_channel=40
    )
    await task_manager.start()


if __name__ == "__main__":
    asyncio.run(main())
