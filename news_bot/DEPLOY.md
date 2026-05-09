# Deploy to Railway (Recommended)

## 1. Prepare GitHub Repo

```bash
cd news_bot
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/news-bot.git
git push -u origin main
```

## 2. Deploy to Railway

1. Go to [railway.app](https://railway.app)
2. Sign up with GitHub
3. Click "New Project" → "Deploy from GitHub repo"
4. Select your repo
5. Add environment variables:

   - `PORT` = `8000`
   - `TELEGRAM_BOT_TOKEN` = your bot token
   - `TELEGRAM_CHAT_ID` = your group chat ID

6. Set start command: `python main.py`

## 3. Alternative - Deploy to Render

1. Go to [render.com](https://render.com)
2. Sign up with GitHub
3. Click "New" → "Web Service"
4. Connect your GitHub repo
5. Set:
   - Build command: `pip install -r requirements.txt`
   - Start command: `python main.py`
6. Add environment variables same as Railway

---

## Local Development

```bash
cd news_bot
pip install -r requirements.txt
cp config.example.yaml config.yaml
# Edit config.yaml with your tokens
python main.py
```

## Supported Keywords for Stock Market

- stock, market, shares, trading
- nasdaq, nyse, sensex, nifty
- economy, fed, inflation
-ipo, wall street, earnings
