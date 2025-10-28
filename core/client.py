from pyrogram import Client
from actual.config import TELEGRAM_API_ID, TELEGRAM_API_HASH


def create_telegram_client() -> Client:
    """Создает экземпляр Pyrogram Client, привязанный к текущему event loop.

    Важно создавать клиент внутри функции/корутины, а не на уровне модуля,
    чтобы избежать конфликтов разных event loop при использовании asyncio.run.
    """
    return Client(
        "parser123test",
        TELEGRAM_API_ID,
        TELEGRAM_API_HASH,
        ipv6=False,
        proxy=None,
    )
