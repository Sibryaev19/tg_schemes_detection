import logging
from datetime import datetime

logger = logging.getLogger("tg_app.parser")

class TaskManager:
    def __init__(self, DB, parser, giga_module, max_posts_from_channel=30):
        self.DB = DB
        self.parser = parser
        self.giga_module = giga_module
        self.max_posts_from_channel = max_posts_from_channel

        self.channels = None
        self.bad_channels = []
        self.queue = None

        self.posts_with_key_words = []
        self._start_dttm = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    async def end(self):
        self.DB.write_last_dttm(self._start_dttm)
        if len(self.posts_with_key_words) > 0:
            await self.gigachat_check()
        if len(self.bad_channels) > 0:
            new_list = list(set(self.channels) - set(self.bad_channels))
            self.DB.rewrite_channels(new_list)
        self.DB.close_connection()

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
                    if len(posts) > 0:
                        self.posts_with_key_words += posts
                        if len(self.posts_with_key_words) >= 10:
                            await self.gigachat_check()

                if len(self.queue) == 0:
                    self.parser.is_new_channel = True
                    await self.check_new_channels()
        finally:
            await self.end()

    async def check_new_channels(self):
        new_channels = self.parser.get_new_channels()
        if len(new_channels) == 0:
            return 0
        new_uniq_channels = []
        for channel in new_channels:
            if channel not in self.channels and channel is not None:
                logger.info(f"Найден новый канал: {channel}")
                new_uniq_channels.append(channel)

        self.channels += new_uniq_channels
        self.queue += new_uniq_channels

    async def gigachat_check(self):
        text_arr = []
        result_arr = []
        for post in self.posts_with_key_words:
            text_arr.append(post["text"])
            if len(text_arr) == 5:
                result_arr.append(self.giga_module.detect_fraud(text_arr))
                text_arr = []
        if len(text_arr) > 0:
            result_arr.append(self.giga_module.detect_fraud(text_arr))

        if any(result_arr):
            fraud_posts = []
            for i in range(len(result_arr)):
                if result_arr[i]:
                    fraud_posts.append(self.posts_with_key_words[i])
            self.DB.insert_posts(fraud_posts)
        self.posts_with_key_words = []
