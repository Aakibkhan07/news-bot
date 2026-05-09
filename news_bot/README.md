# Global News Bot for Telegram

Bot that filters news globally and sends updates to your Telegram group throughout the day.

## Setup

### 1. Get API Keys

**Telegram Bot:**
1. Open Telegram and chat with @BotFather
2. Send `/newbot` and follow instructions
3. Copy the bot token

**NewsAPI:**
1. Sign up at https://newsapi.org/register
2. Get your free API key

### 2. Get Telegram Group ID

1. Add your bot to the group
2. Send a message in the group
3. Visit: `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates`
4. Find the `chat.id` in the response (format: `-100xxxxxxxxxx`)

### 3. Configure

Edit `config.yaml`:

```yaml
telegram:
  bot_token: "YOUR_BOT_TOKEN"
  chat_ids:
    - "-1001234567890"  # Your group ID

news:
  api_key: "YOUR_NEWSAPI_KEY"
  keywords:
    - "technology"
    - "artificial intelligence"
    - "startup"
  language: "en"

scheduler:
  update_interval_minutes: 60
  send_interval_minutes: 180
  active_hours:
    start: 8
    end: 22
```

### 4. Install & Run

```bash
cd news_bot
pip install -r requirements.txt
python main.py
```

## Bot Commands

| Command | Description |
|---------|-------------|
| `/start` | Start the bot |
| `/news` | Get latest filtered news |
| `/digest` | Get daily summary |
| `/help` | Show help |

## Features

- Fetches news from NewsAPI based on your keywords
- Filters and deduplicates articles
- Sends periodic updates to Telegram group
- Active hours configurable (e.g., 8 AM - 10 PM)
- Markdown formatted messages with links

## Project Structure

```
news_bot/
├── config.yaml      # Configuration
├── news_fetcher.py  # News fetching logic
├── telegram_bot.py  # Telegram bot handlers
├── scheduler.py     # Update scheduler
├── main.py          # Entry point
└── requirements.txt
```
