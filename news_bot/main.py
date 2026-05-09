import yaml
import asyncio
import logging
import signal
import sys
from datetime import datetime
from aiohttp import web
from scheduler import NewsScheduler

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

scheduler = None


async def health_check(request):
    return web.Response(text='OK')


async def fetch_news(request):
    global scheduler
    if scheduler is None:
        return web.Response(text='Scheduler not initialized', status=500)

    await scheduler.fetch_and_store_news()
    return web.Response(text=f'Fetched {len(scheduler.fetched_articles)} articles')


async def send_update(request):
    global scheduler
    if scheduler is None:
        return web.Response(text='Scheduler not initialized', status=500)

    if scheduler.fetched_articles:
        await scheduler.send_periodic_update()
        return web.Response(text='Update sent to group')
    return web.Response(text='No articles to send')


class CloudNewsScheduler(NewsScheduler):
    async def run_scheduler(self):
        while True:
            try:
                await self.fetch_and_store_news()
                if self.is_within_active_hours():
                    await self.send_periodic_update()
                await asyncio.sleep(self.send_interval * 60)
            except asyncio.CancelledError:
                logger.info("Scheduler stopped")
                break
            except Exception as e:
                logger.error(f"Error in scheduler: {e}")
                await asyncio.sleep(60)


async def init_app():
    global scheduler

    try:
        with open('config.yaml', 'r') as f:
            config = yaml.safe_load(f)
    except FileNotFoundError:
        logger.error("config.yaml not found")
        sys.exit(1)

    if config['telegram']['bot_token'] == "YOUR_TELEGRAM_BOT_TOKEN":
        logger.error("Please update your Telegram bot token in config.yaml")
        sys.exit(1)

    scheduler = CloudNewsScheduler('config.yaml')
    logger.info("News Bot started!")

    asyncio.create_task(scheduler.run_scheduler())


def signal_handler(signum, frame):
    logger.info("Received shutdown signal")
    sys.exit(0)


def main():
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    app = web.Application()
    app.router.add_get('/', health_check)
    app.router.add_get('/fetch', fetch_news)
    app.router.add_get('/send', send_update)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    asyncio.run(init_app())

    web.run_app(app, host='0.0.0.0', port=int(os.environ.get('PORT', 8000)))


if __name__ == "__main__":
    import os
    main()
