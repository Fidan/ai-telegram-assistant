from config import OPENAI_MODEL
from telegram import Update
from telegram.ext import (
    Application,
    MessageHandler,
    filters,
    ContextTypes,
    CommandHandler,
)
from telegram.constants import ChatAction

from clients.openai_client import OpenAIClient
from sessions.session_manager import SessionManager

from telegram.error import TimedOut, NetworkError

import asyncio
import logging

logger = logging.getLogger(__name__)


class TelegramBot:
    def __init__(self, telegram_token: str, session_manager: SessionManager):
        self.session_manager = session_manager
        self.app = (
            Application.builder()
            .token(telegram_token)
            .post_init(self._on_startup)
            .post_shutdown(self._on_shutdown)
            .build()
        )

        self._network_errors = 0

    async def _on_startup(self, application: Application) -> None:
        logger.info("Bot started")

    async def _on_shutdown(self, application: Application) -> None:
        logger.info("Bot stopped")

    async def _safe_reply(self, update: Update, text: str) -> None:
        try:
            await update.message.reply_text(text)
        except (TimedOut, NetworkError) as e:
            logger.error("Не удалось отправить ответ в Telegram: %s", e)

    async def on_message(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        logger.info("Message: %s", update.message.text)
        try:
            await update.message.reply_chat_action(ChatAction.TYPING)
            client = self.session_manager.get(update.effective_user.id)
            # answer = await asyncio.to_thread(client.send, update.message.text)
            message = await update.message.reply_text("Thinking...")
            # message = await self._safe_reply(update, answer)
            text = ""
            async for chunk in client.stream(update.message.text):
                text += chunk
                await message.edit_text(text)

        except (TimedOut, NetworkError) as e:
            logger.error("Сетевая ошибка при обработке сообщения: %s", e)
            await self._safe_reply(update, "Проблема с сетью. Попробуйте ещё раз.")
        except Exception:
            logger.exception("Ошибка при обработке сообщения")
            await self._safe_reply(update, "Произошла ошибка. Попробуйте позже.")

    async def on_error(self, update, context):
        err = context.error
        if isinstance(err, (NetworkError, TimedOut)):
            self._network_errors += 1
            logger.warning("Сетевая ошибка #%s: %s", self._network_errors, err)
            if self._network_errors >= 5:
                logger.warning("Слишком много ошибок, перезапускаю polling...")
                await context.application.stop()
        else:
            logger.error("Необработанная ошибка: %s", err)

    def run(self) -> None:
        try:
            self._register_handlers()
            self.app.run_polling()
        except (TimedOut, NetworkError) as e:
            logger.error(f"🌐 Connection error: {type(e).__name__}: {e}")
            raise
        except Exception as e:
            logger.critical(f"💥 Fatal error: {type(e).__name__}: {e}", exc_info=False)
            raise

    def _register_handlers(self) -> None:
        self.app.add_error_handler(self.on_error)
        self.app.add_handler(
            MessageHandler(filters.TEXT & ~filters.COMMAND, self.on_message)
        )
        self.app.add_handler(CommandHandler("start", self.start))
        self.app.add_handler(CommandHandler("help", self.help))
        self.app.add_handler(CommandHandler("clear", self.clear))
        self.app.add_handler(CommandHandler("stats", self.stats))

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Sends explanation on how to use bot"""
        await update.message.reply_text("Привет! Это AI бот.")

    async def help(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Clear user session."""
        await update.message.reply_text(
            "🤖 AI Telegram Bot\n\n"
            "Команды:\n\n"
            "/start — начать работу\n"
            "/help — помощь\n"
            "/stats — Статистика\n"
            "/clear — очистить историю\n\n"
            "Просто отправь сообщение, и я отвечу."
        )

    async def stats(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Clear user session."""

        client = self.session_manager.get(update.effective_user.id)

        await update.message.reply_text(
            "📊 Статистика\n\n"
            f"Сообщений в истории: {client.messages_count}\n\n"
            "Модель:\n"
            f"{OPENAI_MODEL}\n\n"
            "История:\n"
            f"{client.dialogs_count} диалогов\n"
        )

    async def clear(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Clear user session."""
        self.session_manager.remove(update.effective_user.id)
        await update.message.reply_text("Чат очищен!")
