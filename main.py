import asyncio
from actual.local_db.db_immitation import DB
from core.parser import parse_channel
from actual.core.client import create_telegram_client


async def main():
    channels = await DB.get_channels()
    client = create_telegram_client()
    async with client:
        me = await client.get_me()
        print(f"Аккаунт: {me.first_name}")

        for channel in channels[4:]:
            print(channel)
            await parse_channel(client, channel_name=channel, limit=10)
        # await parse_channel(client, channel_name=channels[0])


if __name__ == "__main__":
    asyncio.run(main())
