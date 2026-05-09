import yaml
import asyncio
from datetime import datetime, time
from news_fetcher import NewsFetcher
from telegram_bot import TelegramBot
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NewsScheduler:
    def __init__(self, config_path: str):
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)

        self.telegram_config = self.config.get('telegram', {})
        self.news_config = self.config.get('news', {})
        self.scheduler_config = self.config.get('scheduler', {})

        self.bot_token = self.telegram_config.get('bot_token')
        self.chat_ids = self.telegram_config.get('chat_ids', [])
        self.api_key = self.news_config.get('api_key')
        self.keywords = self.news_config.get('keywords', [])
        self.language = self.news_config.get('language', 'en')
        self.country = self.news_config.get('country', 'us')

        self.fetch_interval = self.scheduler_config.get('update_interval_minutes', 60)
        self.send_interval = self.scheduler_config.get('send_interval_minutes', 180)
        self.active_start = self.scheduler_config.get('active_hours', {}).get('start', 8)
        self.active_end = self.scheduler_config.get('active_hours', {}).get('end', 22)

        self.news_fetcher = NewsFetcher(
            api_key=self.api_key,
            keywords=self.keywords,
            language=self.language,
            country=self.country
        )

        self.telegram_bot = TelegramBot(
            bot_token=self.bot_token,
            chat_ids=self.chat_ids
        )

        self.fetched_articles = []
        self.last_fetch = None

    def is_within_active_hours(self) -> bool:
        current_hour = datetime.now().hour
        return self.active_start <= current_hour < self.active_end

    async def fetch_and_store_news(self):
        logger.info("Fetching latest news...")
        articles = self.news_fetcher.fetch_news()
        self.fetched_articles = articles
        self.last_fetch = datetime.now()
        logger.info(f"Fetched {len(articles)} articles")

    async def send_periodic_update(self):
        if not self.fetched_articles:
            await self.fetch_and_store_news()

        if not self.is_within_active_hours():
            logger.info("Outside active hours, skipping update")
            return

        logger.info("Sending periodic update to group...")
        await self.telegram_bot.send_group_update(self.fetched_articles[:10])

    async def send_daily_digest(self):
        if not self.fetched_articles:
            await self.fetch_and_store_news()

        logger.info("Sending daily digest...")
        await self.telegram_bot.send_daily_digest(
            self.fetched_articles,
            time_period=datetime.now().strftime("%B %d, %Y")
        )

    async def run_scheduler(self):
        fetch_count = 0
        digest_count = 0

        while True:
            try:
                await asyncio.sleep(60)

                fetch_count += 1
                if fetch_count >= self.fetch_interval:
                    await self.fetch_and_store_news()
                    fetch_count = 0

                digest_count += 1
                if digest_count >= self.send_interval and self.is_within_active_hours():
                    await self.send_periodic_update()
                    digest_count = 0

            except asyncio.CancelledError:
                logger.info("Scheduler stopped")
                break
            except Exception as e:
                logger.error(f"Error in scheduler: {e}")
                await asyncio.sleep(60)


async def main():
    scheduler = NewsScheduler('config.yaml')

    try:
        logger.info("Starting News Bot...")
        await scheduler.run_scheduler()
    except KeyboardInterrupt:
        logger.info("Shutting down...")


if __name__ == "__main__":
    asyncio.run(main())
