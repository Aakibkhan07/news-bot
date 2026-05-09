from telegram import Bot, BotCommandScopeDefault
from telegram.ext import CommandHandler, MessageHandler, Application, ContextTypes
from telegram.error import TelegramError
from typing import List
import logging
import asyncio

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TelegramBot:
    def __init__(self, bot_token: str, chat_ids: list):
        self.bot_token = bot_token
        self.chat_ids = chat_ids
        self.bot = Bot(token=bot_token)

    async def send_message(self, chat_id: str, text: str, parse_mode: str = "Markdown"):
        try:
            await self.bot.send_message(
                chat_id=chat_id,
                text=text,
                parse_mode=parse_mode,
                disable_web_page_preview=False
            )
            logger.info(f"Message sent to {chat_id}")
            return True
        except TelegramError as e:
            logger.error(f"Error sending message to {chat_id}: {e}")
            return False

    async def send_group_update(self, articles: List[dict]):
        if not articles:
            logger.info("No articles to send")
            return

        header = "🌍 *Global News Update*\n"
        header += f"📊 {len(articles)} articles for you\n"
        header += "━━━━━━━━━━━━━━━━━━━━━\n\n"

        await self.send_message(self.chat_ids[0], header)

        for i, article in enumerate(articles[:10], 1):
            from news_fetcher import NewsFetcher
            fetcher = NewsFetcher("", [])
            message = fetcher.format_article(article, i)
            await self.send_message(self.chat_ids[0], message)
            await asyncio.sleep(2)

    async def send_daily_digest(self, articles: List[dict], time_period: str = "today"):
        header = f"📬 *Daily News Digest* - {time_period}\n"
        header += f"📊 {len(articles)} top stories\n"
        header += "━━━━━━━━━━━━━━━━━━━━━\n\n"

        await self.send_message(self.chat_ids[0], header)

        for i, article in enumerate(articles[:15], 1):
            title = article.get("title", "No Title")
            url = article.get("url", "")
            source = article.get("source", {}).get("name", "Unknown")

            message = f"{i}. [{title}]({url})\n   📍 {source}\n"
            await self.send_message(self.chat_ids[0], message)
            await asyncio.sleep(1.5)

    async def broadcast_to_all(self, message: str):
        for chat_id in self.chat_ids:
            await self.send_message(chat_id, message)
            await asyncio.sleep(1)

    def get_bot_info(self):
        return self.bot.get_me()
