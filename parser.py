from bs4 import BeautifulSoup
import requests
import httpx
import logging
import time

from local_db.db_immitation import DB
logger = logging.getLogger("tg_app.parser")


def extract_channel_name(link):
    if link.startswith('https://t.me/'):
        parts = link.split('/')
        if len(parts) >= 4:
            return parts[3]
    return None


def get_links_from_post(post):
    links = post.find_all('a')
    return [extract_channel_name(link['href']) for link in links if link.get('href')]


class TgParser:
    def __init__(self):
        self.new_channels = set()

    def parse_one_post(self, message, channel_name):

        # тут мы получаем все каналы, на которые ссылаются в данном канале, для того, чтобы потом обработать их
        for channel in get_links_from_post(message):
            if channel is not None and channel != channel_name:
                self.new_channels.add(channel)

        # Текст сообщения
        text_elem = message.find('div', class_='tgme_widget_message_text')
        text = text_elem.get_text() if text_elem else ''

        # Дата сообщения
        date_elem = message.find('time', class_='time')
        date = date_elem.get('datetime') if date_elem else ''

        # Количество просмотров
        views_elem = message.find('span', class_='tgme_widget_message_views')
        views = views_elem.get_text(strip=True) if views_elem else ''

        post = {
            "text": text,
            "date": date,
            "views": views
        }
        return post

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
                        logger.warning(f"В канале {channel_name} найдено только {len(messages)} постов, вместо {limit}!")
                        break
                    messages += new_posts[::-1]
                    prev_link = soup.find('a', class_='tme_messages_more')
                    if prev_link:
                        url = "https://t.me" + prev_link['href']
                    time.sleep(0.5)

                post_arr = []
                for message in messages[:limit]:
                    post = self.parse_one_post(message, channel_name)
                    post_arr.append(post)
                logger.info(f"Посты канала {channel_name} спаршены!")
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
        return None
