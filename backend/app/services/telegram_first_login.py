"""
Telegram first-login script.

Run once to authenticate and persist the session:
    cd backend
    python -m app.services.telegram_first_login

After running, smap_telegram.session will be created and subsequent
API calls will work without user interaction.
"""

import asyncio
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from app.config import settings
from app.services.telegram_client import SESSION_PATH


async def main():
    if not settings.TELEGRAM_API_ID or not settings.TELEGRAM_API_HASH:
        print("ERROR: Set TELEGRAM_API_ID and TELEGRAM_API_HASH in backend/.env first.")
        return

    try:
        from telethon import TelegramClient
    except ImportError:
        print("ERROR: telethon not installed. Run: pip install telethon")
        return

    print(f"Session will be saved to: {SESSION_PATH}.session")
    client = TelegramClient(SESSION_PATH, int(settings.TELEGRAM_API_ID), settings.TELEGRAM_API_HASH)
    await client.start()
    me = await client.get_me()
    print(f"Logged in as: {me.first_name} (@{me.username})")
    print("Session saved. You can now use the Telegram API endpoints.")
    await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
