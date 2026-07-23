import time

from openai import api_key
from clients.openai_client import OpenAIClient
from sessions.session_manager import SessionManager
from telegram_bot import TelegramBot
from config import OPENAI_API_KEY, OPENAI_API_URL, OPENAI_MODEL, TELEGRAM_TOKEN

import logging
from log_config import setup_logging

logger = logging.getLogger(__name__)


def main():
    setup_logging()

    if not TELEGRAM_TOKEN:
        logger.critical("❌ TELEGRAM_TOKEN is not set in config!")
        return

    if not OPENAI_API_KEY:
        logger.critical("❌ OPENAI_API_KEY is not set in config!")
        return

    logger.info(f"✅ OpenAI Model: {OPENAI_MODEL}")
    logger.info(f"✅ OpenAI URL: {OPENAI_API_URL}")
    logger.info(f"✅ Telegram Token: {TELEGRAM_TOKEN[:10]}... (hidden)")

    manager = SessionManager(
        OPENAI_API_KEY, OPENAI_API_URL, OPENAI_MODEL, "Ты телеграм бот"
    )
    while True:
        try:
            bot = TelegramBot(TELEGRAM_TOKEN, manager)
            bot.run()
            # client = OpenAIClient(
            #    api_key=OPENAI_API_KEY,
            #    api_url=OPENAI_API_URL,
            #    model=OPENAI_MODEL,
            #    system_prompt="ты бот",
            # )
            # for chunk in client.stream("Расскажи про Python"):
            #    print(5, chunk)
            logger.info("Rebooting in 5 sec...")
            time.sleep(5)
            break
        except KeyboardInterrupt:
            logger.info("👋 Bot stopped by user (Ctrl+C)")
            break
        except Exception as e:
            logger.critical(f"💥 Fatal error: {e}", exc_info=True)
            time.sleep(5)


if __name__ == "__main__":
    main()
