import asyncio
import logging
from local_db.db_immitation import DB
from logger_config import setup_logging
from config import LOG_FILE_PATH, LOG_LEVEL
from parser import TgParser
from task_manager import TaskManager


async def main():
    setup_logging(LOG_FILE_PATH, LOG_LEVEL)
    logger = logging.getLogger("tg_app.main")

    channels = await DB.get_channels()
    logger.info(f"Найдено каналов для парсинга: {len(channels)}")

    parser = TgParser()
    task_manager = TaskManager(
        DB,
        parser,
        max_posts_from_channel=10
    )
    await task_manager.start()


if __name__ == "__main__":
    asyncio.run(main())
