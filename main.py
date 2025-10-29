import asyncio
import logging
from local_db.db_immitation import DB
from logger_config import setup_logging
from config import LOG_FILE_PATH, LOG_LEVEL
from parser import TgParser


async def main():
    setup_logging(LOG_FILE_PATH, LOG_LEVEL)
    logger = logging.getLogger("tg_app.main")

    channels = await DB.get_channels()
    logger.info(f"Найдено каналов для парсинга: {len(channels)}")

    parser = TgParser()

    for channel in channels[1:2]:
        logger.info(f"Старт парсинга канала: {channel}")
        posts = await parser.parse_channel(channel, limit=30)
        logger.info(f"Получено постов: {len(posts)} | канал: {channel}")
        DB.write_posts(posts)


if __name__ == "__main__":
    asyncio.run(main())
