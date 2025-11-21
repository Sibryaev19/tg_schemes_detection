import os
import logging
from dateutil import parser as dttm_parser
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from datetime import datetime
import json

logger = logging.getLogger("tg_app.DB")

def save_dict_to_json(data_dict, filename):
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data_dict, f, ensure_ascii=False, indent=4)

def load_dict_from_json(filename):
    with open(filename, 'r', encoding='utf-8') as f:
        return json.load(f)

class DBImitation:
    def __init__(self, dbname, user, password, host="localhost", port="5432"):
        current_dir = os.path.dirname(os.path.abspath(__file__))
        self._posts_file_name = os.path.join(current_dir, 'result.txt')
        self._channels_file_name = os.path.join(current_dir, 'test_channels.txt')
        self._save_states_file = os.path.join(current_dir, 'params.txt')

        self.db_params = {
            'dbname': dbname,
            'user': user,
            'password': password,
            'host': host,
            'port': port
        }

        if not os.path.isfile(self._save_states_file):
            with open(self._save_states_file, "w", encoding="utf-8") as f:
                json.dump({}, f)
        self.connection = None

    def connect(self):
        try:
            self.connection = psycopg2.connect(**self.db_params)
            logger.info("Успешное подключение к БД")
            return True
        except Exception as e:
            logger.critical(f"Ошибка подключения к БД: {e}")
            return False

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

    # async def write_post(self, post_data):
    #     with open(self._posts_file_name, 'a', encoding='utf-8') as file:
    #         for key in post_data.keys():
    #             file.write(f"{key} = {post_data[key]}\n")
    #         file.write('\n')
    #
    # async def write_posts(self, post_arr):
    #     for post in post_arr:
    #         await self.write_post(post)

    def get_last_check_dtime(self):
        try:
            states = load_dict_from_json(self._save_states_file)
            return states.get('last_check_dtime', '1970-01-01 00:00:00')
        except Exception as e:
            logger.critical(f"Ошибка получения параметров: {e}")
            return '1970-01-01 00:00:00'

    def write_last_check_dttm(self, last_date):
        try:
            states = load_dict_from_json(self._save_states_file)
            states['last_check_dtime'] = last_date
            save_dict_to_json(states, self._save_states_file)
        except Exception as e:
            logger.critical(f"Ошибка при записи даты: {e}")

    def get_last_send_email_dtime(self):
        try:
            states = load_dict_from_json(self._save_states_file)
            return states.get('last_send_email_dtime', '1970-01-01 00:00:00')
        except Exception as e:
            logger.critical(f"Ошибка получения параметров: {e}")
            return '1970-01-01 00:00:00'

    def write_last_send_email_dttm(self, last_date):
        try:
            states = load_dict_from_json(self._save_states_file)
            states['last_send_email_dtime'] = last_date
            save_dict_to_json(states, self._save_states_file)
        except Exception as e:
            logger.critical(f"Ошибка при записи даты: {e}")

    def create_database(self):
        """Создание базы данных если она не существует"""
        try:
            # Подключаемся к базе данных postgres по умолчанию
            temp_params = self.db_params.copy()
            temp_params['dbname'] = 'postgres'
            conn = psycopg2.connect(**temp_params)
            conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
            cursor = conn.cursor()

            # Проверяем существование БД
            cursor.execute("SELECT 1 FROM pg_catalog.pg_database WHERE datname = %s",
                           (self.db_params['dbname'],))
            exists = cursor.fetchone()

            if not exists:
                cursor.execute(f"CREATE DATABASE {self.db_params['dbname']}")
                logger.info(f"База данных {self.db_params['dbname']} создана")
            else:
                logger.info(f"База данных {self.db_params['dbname']} уже существует")

            cursor.close()
            conn.close()
            return True

        except Exception as e:
            logger.error(f"Ошибка при создании БД: {e}")
            return False

    def create_table(self):
        """Создание таблицы для хранения постов"""
        try:
            if not self.connection:
                self.connect()

            cursor = self.connection.cursor()

            create_table_query = """
            CREATE TABLE IF NOT EXISTS posts (
                id TEXT PRIMARY KEY,
                dttm TIMESTAMP NOT NULL,
                hub TEXT,
                category_name TEXT,
                url TEXT NOT NULL,
                type TEXT,
                title TEXT,
                text TEXT,
                views_count BIGINT DEFAULT 0,
                like_count BIGINT DEFAULT 0,
                repost_count BIGINT DEFAULT 0,
                comments_count BIGINT DEFAULT 0,
                rating NUMERIC(10,2) DEFAULT 0.00,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """

            # Создаем таблицу
            cursor.execute(create_table_query)

            # Создаем индексы для улучшения производительности
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_posts_dttm ON posts(dttm);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_posts_hub ON posts(hub);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_posts_category ON posts(category_name);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_posts_rating ON posts(rating DESC);")

            self.connection.commit()
            cursor.close()
            logger.info("Таблица 'posts' создана или уже существует")
            return True

        except Exception as e:
            logger.error(f"Ошибка при создании таблицы: {e}")
            if self.connection:
                self.connection.rollback()
            return False

    def insert_post(self, post_data):
        """Вставка одного поста в БД"""
        try:
            if not self.connection:
                self.connect()

            cursor = self.connection.cursor()

            insert_query = """
            INSERT INTO posts 
            (id, dttm, hub, category_name, url, type, title, text, 
             views_count, like_count, repost_count, comments_count, rating)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (id) DO UPDATE SET
                dttm = EXCLUDED.dttm,
                hub = EXCLUDED.hub,
                category_name = EXCLUDED.category_name,
                url = EXCLUDED.url,
                type = EXCLUDED.type,
                title = EXCLUDED.title,
                text = EXCLUDED.text,
                views_count = EXCLUDED.views_count,
                like_count = EXCLUDED.like_count,
                repost_count = EXCLUDED.repost_count,
                comments_count = EXCLUDED.comments_count,
                rating = EXCLUDED.rating,
                updated_at = CURRENT_TIMESTAMP;
            """

            cursor.execute(insert_query, (
                post_data.get('id'),
                post_data.get('dttm'),
                post_data.get('hub'),
                post_data.get('category_name'),
                post_data.get('url'),
                post_data.get('type'),
                post_data.get('title'),
                post_data.get('text'),
                post_data.get('views_count', 0),
                post_data.get('like_count', 0),
                post_data.get('repost_count', 0),
                post_data.get('comments_count', 0),
                post_data.get('rating', 0.0)
            ))

            self.connection.commit()
            cursor.close()
            logger.info(f"Пост {post_data.get('id')} успешно добавлен/обновлен")
            return True

        except Exception as e:
            logger.error(f"Ошибка при вставке поста: {e}")
            if self.connection:
                self.connection.rollback()
            return False

    def insert_posts(self, posts_data):
        """Массовая вставка постов в БД"""
        try:
            if not self.connection:
                self.connect()

            cursor = self.connection.cursor()

            insert_query = """
            INSERT INTO posts 
            (id, dttm, hub, category_name, url, type, title, text, 
             views_count, like_count, repost_count, comments_count, rating)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (id) DO UPDATE SET
                dttm = EXCLUDED.dttm,
                hub = EXCLUDED.hub,
                category_name = EXCLUDED.category_name,
                url = EXCLUDED.url,
                type = EXCLUDED.type,
                title = EXCLUDED.title,
                text = EXCLUDED.text,
                views_count = EXCLUDED.views_count,
                like_count = EXCLUDED.like_count,
                repost_count = EXCLUDED.repost_count,
                comments_count = EXCLUDED.comments_count,
                rating = EXCLUDED.rating,
                updated_at = CURRENT_TIMESTAMP;
            """

            # Подготавливаем данные для вставки
            data_to_insert = []
            for post in posts_data:
                data_to_insert.append((
                    post.get('id'),
                    post.get('dttm'),
                    post.get('hub'),
                    post.get('category_name'),
                    post.get('url'),
                    post.get('type'),
                    post.get('title'),
                    post.get('text'),
                    post.get('views_count', 0),
                    post.get('like_count', 0),
                    post.get('repost_count', 0),
                    post.get('comments_count', 0),
                    post.get('rating', 0.0)
                ))

            cursor.executemany(insert_query, data_to_insert)
            self.connection.commit()
            cursor.close()

            logger.info(f"Успешно добавлено/обновлено {len(posts_data)} постов")
            return True

        except Exception as e:
            logger.error(f"Ошибка при массовой вставке постов: {e}")
            if self.connection:
                self.connection.rollback()
            return False

    def get_post_by_id(self, post_id):
        """Получение поста по ID"""
        try:
            if not self.connection:
                self.connect()

            cursor = self.connection.cursor()
            cursor.execute("SELECT * FROM posts WHERE id = %s", (post_id,))
            result = cursor.fetchone()
            cursor.close()

            return result

        except Exception as e:
            logger.error(f"Ошибка при получении поста: {e}")
            return None

    def get_posts(self, min_dttm='1970-01-01 00:00:00'):
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT * FROM posts WHERE created_at >= %s", (min_dttm,))

            result = {
                "rows": cursor.fetchall(),
                "headers": [desc[0] for desc in cursor.description]
            }
            cursor.close()
            logger.info(f"Получено {len(result['rows'])} постов!")
            return result
        except Exception as e:
            logger.error(f"Ошибка при получении постов: {e}")
            return None

    def close_connection(self):
        """Закрытие соединения с БД"""
        if self.connection:
            self.connection.close()
            logger.info("Соединение с БД закрыто")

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
