from bs4 import BeautifulSoup
import requests
import httpx
import logging
import time
import re
import ahocorasick

from local_db.db_immitation import DB
logger = logging.getLogger("tg_app.parser")


def extract_channel_name(link):
    if link.startswith('https://t.me/'):
        parts = link.split('/')
        if len(parts) >= 4:
            channel_name = parts[3]
            if channel_name[0] != '+':
                return channel_name
    return None


def get_links_from_post(post):
    links = post.find_all('a')
    return [extract_channel_name(link['href']) for link in links if link.get('href')]


def create_searcher(keywords):
    automaton = ahocorasick.Automaton()
    for idx, word in enumerate(keywords):
        automaton.add_word(word, word)
    automaton.make_automaton()
    return automaton


def create_keywords_pattern(keywords):
    patterns = []
    for key_arr in keywords:
        pattern = create_searcher(key_arr)
        patterns.append(pattern)
    return patterns


def sum_reactions_from_text(text):
    import re
    parts = re.findall(r'(\d+\.?\d*)[kKmM]?', text)
    total_react = 0
    for part in parts:
        if part[-1].lower() == 'k':
            total_react += int(float(part[:-1]) * 1000)
        elif part[-1].lower() == 'm':
            total_react += int(float(part[:-1])*1000000)
        else:
            total_react += int(part)
    return total_react


class TgParser:
    def __init__(self, keywords):
        self.patterns = create_keywords_pattern(keywords)

        self.new_channels = set()

    def parse_one_post(self, message, channel_name, new_channels):

        # тут мы получаем все каналы, на которые ссылаются в данном канале, для того, чтобы потом обработать их
        for channel in get_links_from_post(message):
            if channel is not None and channel != channel_name:
                new_channels.add(channel)

        # Текст сообщения
        text_elem = message.find('div', class_='tgme_widget_message_text')
        text = text_elem.get_text() if text_elem else ''
        if not self.check_text(text):
            return {}, False

        # Дата сообщения
        date_elem = message.find('time', class_='time')
        date = date_elem.get('datetime') if date_elem else ''

        # Количество просмотров
        views_elem = message.find('span', class_='tgme_widget_message_views')
        views = views_elem.get_text(strip=True) if views_elem else ''

        link_elem = message.find('a', class_='tgme_widget_message_date')
        link = link_elem.get('href') if link_elem else ''

        reactions_elem = message.find('div', class_='tgme_widget_message_reactions')
        reactions = -1
        if reactions_elem is not None:
            reactions = sum_reactions_from_text(reactions_elem.text)


        post = {
            "text": text,
            "date": date,
            "views": views,
            "link": link,
            "reactions": reactions
        }
        return post, True

    def check_text(self, text):
        for pattern in self.patterns:
            if not any(True for _ in pattern.iter(text)):
                return False
        return True

    async def parse_channel(self, channel_name, limit=20):
        channel_url = f"https://t.me/s/{channel_name}"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Cache-Control': 'max-age=0',
        }

        try:
            async with httpx.AsyncClient(
                    timeout=30.0,
                    follow_redirects=True
            ) as http_client:
                # First request to get the page with messages
                response = await http_client.get(channel_url, headers=headers)
                response.raise_for_status()

                url = channel_url
                messages = []

                while len(messages) < limit:
                    response = requests.get(url)
                    soup = BeautifulSoup(response.text, 'html.parser')
                    new_posts = soup.find_all('div', class_='tgme_widget_message')
                    if len(new_posts) == 0:
                        if len(messages) == 0:
                            logger.info(f"Канал {channel_name} недоступен или не является каналом!")
                            return None
                        else:
                            logger.info(f"В канале {channel_name} найдено только {len(messages)} постов, вместо {limit}!")
                        break
                    messages += new_posts[::-1]
                    prev_link = soup.find('a', class_='tme_messages_more')
                    if prev_link:
                        url = "https://t.me" + prev_link['href']
                    time.sleep(0.5)

                post_arr = []
                new_channels = set()
                for message in messages[:limit]:
                    post, is_fraud = self.parse_one_post(message, channel_name, new_channels)
                    if is_fraud:
                        post_arr.append(post)
                logger.info(f"Посты канала {channel_name} спаршены!")
                if len(post_arr) > 0:
                    self.new_channels.update(new_channels)
                return post_arr

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error fetching Telegram channel @{channel_name}: {e.response.status_code}")
        except httpx.RequestError as e:
            logger.error(f"Request error while fetching Telegram channel @{channel_name}: {e}")
        except Exception as e:
            logger.error(f"Error fetching Telegram channel @{channel_name}: {e}", exc_info=True)

        return []

    def get_new_channels(self):
        if len(self.new_channels) > 0:
            new_channels = self.new_channels
            self.new_channels = set()
            return new_channels
        return []
