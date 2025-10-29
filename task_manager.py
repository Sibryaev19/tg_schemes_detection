import logging

logger = logging.getLogger("tg_app.parser")

class TaskManager:
    def __init__(self, DB, parser, max_posts_from_channel=30):
        self.DB = DB
        self.parser = parser
        self.max_posts_from_channel = max_posts_from_channel

        self.channels = None
        self.queue = None

    async def start(self):
        self.channels = await self.DB.get_channels()
        self.queue = self.channels.copy()
        logger.info(f"Найдено каналов для парсинга: {len(self.channels)}")

        while len(self.queue) > 0:
            channel = self.queue.pop(0)
            logger.info(f"Старт парсинга канала: {channel}")
            posts = await self.parser.parse_channel(channel, limit=self.max_posts_from_channel)
            logger.info(f"Получено постов: {len(posts)} | канал: {channel}")
            await self.DB.write_posts(posts)

            if len(self.queue) == 0:
                await self.check_new_channels()

    async def check_new_channels(self):
        new_channels = self.parser.get_new_channels()
        new_uniq_channels = []
        for channel in new_channels:
            if channel not in self.channels and channel is not None:
                logger.info(f"Найден новый канал: {channel}")
                new_uniq_channels.append(channel)

        await self.DB.add_channels(new_uniq_channels)
        self.channels += new_uniq_channels
        self.queue += new_uniq_channels
