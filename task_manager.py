import logging
import re

logger = logging.getLogger("tg_app.parser")

class TaskManager:
    def __init__(self, DB, parser, max_posts_from_channel=30):
        self.DB = DB
        self.parser = parser
        self.max_posts_from_channel = max_posts_from_channel

        self.channels = None
        self.bad_channels = []
        self.queue = None

    async def start(self):
        self.channels = await self.DB.get_channels()
        self.queue = self.channels.copy()
        logger.info(f"Найдено каналов для парсинга: {len(self.channels)}")

        try:
            while len(self.queue) > 0:
                channel = self.queue.pop(0)
                logger.info(f"Старт парсинга канала: {channel}")
                posts = await self.parser.parse_channel(channel, limit=self.max_posts_from_channel)
                if posts is None:
                    # канал не является каналом
                    self.bad_channels.append(channel)
                else:
                    logger.info(f"Получено постов: {len(posts)} | канал: {channel}")
                    await self.DB.write_posts(posts)

                if len(self.queue) == 0:
                    await self.check_new_channels()
        finally:
            if len(self.bad_channels) > 0:
                new_list = list(set(self.channels) - set(self.bad_channels))
                self.DB.rewrite_channels(new_list)
            self.DB.stop()

    async def check_new_channels(self):
        new_channels = self.parser.get_new_channels()
        if len(new_channels) == 0:
            return 0
        new_uniq_channels = []
        for channel in new_channels:
            if channel not in self.channels and channel is not None:
                logger.info(f"Найден новый канал: {channel}")
                new_uniq_channels.append(channel)

        await self.DB.add_channels(new_uniq_channels)
        self.channels += new_uniq_channels
        self.queue += new_uniq_channels
