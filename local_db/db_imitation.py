import os
import logging
from dateutil import parser as dttm_parser

logger = logging.getLogger("tg_app.DB")

class DBImitation:
    def __init__(self):
        current_dir = os.path.dirname(os.path.abspath(__file__))
        self._posts_file_name = os.path.join(current_dir, 'result.txt')
        self._channels_file_name = os.path.join(current_dir, 'test_channels.txt')
        self._dttm_file = os.path.join(current_dir, 'dttm.txt')

    async def connect(self):
        logger.info(f"Типа создано подключение к БД!")

    async def get_channels(self):
        channels_list = []
        with open(self._channels_file_name, 'r') as file:
            for channel in file.readlines():
                channels_list.append(channel[:-1])
        return channels_list

    async def add_channels(self, new_channels_list):
        with open(self._channels_file_name, 'a', encoding='utf-8') as file:
            for channel in new_channels_list:
                file.write(f"{channel}\n")

    def rewrite_channels(self, channels):
        with open(self._channels_file_name, 'w', encoding='utf-8') as file:
            for channel in channels:
                file.write(f"{channel}\n")

    async def write_post(self, post_data):
        with open(self._posts_file_name, 'a', encoding='utf-8') as file:
            for key in post_data.keys():
                file.write(f"{key} = {post_data[key]}\n")
            file.write('\n')

    async def write_posts(self, post_arr):
        for post in post_arr:
            await self.write_post(post)

    def get_last_dtime(self):
        try:
            with open(self._dttm_file, 'r', encoding='utf-8') as file:
                dttm = file.readline().strip()
                dttm_parser.parse(dttm)
                return dttm
        except Exception:
            return "1984-01-01 01:01:01"

    def write_last_dttm(self, last_date):
        with open(self._dttm_file, 'w', encoding='utf-8') as file:
            file.write(f"{last_date}")

    def get_key_words(self):
        key_must = ["сбер", "sber", "мегамарке", "okko", "окко", 'банк', 'bank']
        keywords = [

            # специальные
            "₽", "ставк", "бесплатн", "бабк", "абуз", "баг", "дюп", "хак", "заработ"

            # Финансовые действия
            "заблокирован", "разблокировк", "приостановлен", "ограничен",
            "подозрительн", "несанкционирован", "взлом", "хак"

            # Деньги и выгода
            "выигр", "выплат", "начислен", "возврат",
            "компенсац", "бонус", "преми", "дивиденд", "процент",
            "доходност", "прибыл", "заработок", "акци", "распродаж", "схем", "темк", "тема", "подписк",
            "балл", "халяв", "лови", "переходи", "$", "лавэ", "доход", "поднял", "подним"

            # Срочность и угрозы
            "срочн", "срочно", "немедлен",
            "истекает", "успей", "горящ", "экспресс", "быстр",
            "угроз", "риск", "предупрежден", "внимание",

            # Коды и доступы
            "смс", "парол", "pin", "пин", "кодпроверк",
            "доступ", "авторизац", "идентификац", "верификац",

            # Технические предлоги
            "техническ", "обновлен", "проверк", "уточнен", "анкет",
            "форм", "заявк", "опрос", "опросник", "опросник",

            # Инвестиционные схемы
            "инвести", "пассивн", "трейдер", "портфел",
            "крипт", "биткоин", "btc", "eth", "актив", "инсайд",
            "сигнал", "аналитик", "forex", "форекс",

            # Карты и счета
            "карт", "счет", "кошелек", "платеж", "перевод",
            "реквизит", "visa", "mastercard",

            # Действия (императивы)
            "перейд", "скач", "позвони",
            "введ", "отправ",
            "кликн", "нажм", "заполн",
            "зарегистр", "жми", "нажимай",

            # Призывы к доверию
            "доверен", "проверен", "официальн", "гарант", "безопасн",
            "конфиденциальн", "секрет", r"эксклюзив", r"особый",
            "персонал", "приватн",

            # Манипуляции
            "успевай", "торопи", "поспеши", "шанс", "возможност",
            "бесплатно", "даром", "подар", "бонус",

        ]

        result = [key_must, keywords]
        return result

    def stop(self):
        logger.info(f"Типа подключение к БД было остановлено)")


DB = DBImitation()
