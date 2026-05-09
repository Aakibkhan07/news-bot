import requests
from datetime import datetime
from typing import List, Dict
import logging
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NewsFetcher:
    def __init__(self, api_key: str, keywords: List[str], language: str = "en", country: str = "us"):
        self.keywords = keywords
        self.language = language
        self.country = country
        self.google_news_urls = {
            "en": "https://news.google.com/rss?hl=en-US&gl=US&ceid=US:en",
            "in": "https://news.google.com/rss?hl=en-IN&gl=IN&ceid=IN:en",
            "world": "https://news.google.com/rss?hl=en-US&gl=US&ceid=US:en"
        }

    def _parse_rss(self, text: str) -> List[Dict]:
        articles = []
        import xml.etree.ElementTree as ET

        try:
            root = ET.fromstring(text)
            channel = root.find('channel')
            if channel is not None:
                for item in channel.findall('item')[:30]:
                    article = {
                        "title": self._get_text(item, 'title'),
                        "description": self._get_text(item, 'description'),
                        "url": self._get_text(item, 'link'),
                        "source": self._get_text(item, 'source'),
                        "publishedAt": self._get_text(item, 'pubDate'),
                    }
                    articles.append(article)
        except ET.ParseError as e:
            logger.error(f"Error parsing RSS: {e}")

        return articles

    def _get_text(self, element, tag: str) -> str:
        child = element.find(tag)
        return child.text if child is not None and child.text else ""

    def fetch_news(self) -> List[Dict]:
        all_articles = []
        url = self.google_news_urls.get(self.language, self.google_news_urls["en"])

        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()

            all_articles = self._parse_rss(response.text)
            logger.info(f"Fetched {len(all_articles)} articles from Google News")

        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching Google News: {e}")

        unique_articles = self._deduplicate_articles(all_articles)
        return self._filter_by_keywords(unique_articles)

    def fetch_top_headlines(self) -> List[Dict]:
        all_articles = []
        url = self.google_news_urls.get(self.country, self.google_news_urls["en"])

        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()

            all_articles = self._parse_rss(response.text)

        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching headlines: {e}")

        return self._deduplicate_articles(all_articles)

    def _filter_by_keywords(self, articles: List[Dict]) -> List[Dict]:
        if not self.keywords:
            return articles

        filtered = []
        for article in articles:
            title = article.get("title", "").lower()
            desc = article.get("description", "").lower()

            for keyword in self.keywords:
                if keyword.lower() in title or keyword.lower() in desc:
                    filtered.append(article)
                    break

        return filtered

    def _deduplicate_articles(self, articles: List[Dict]) -> List[Dict]:
        seen_urls = set()
        unique = []

        for article in articles:
            url = article.get("url", "")
            if url and url not in seen_urls:
                seen_urls.add(url)
                unique.append(article)

        return unique

    def format_article(self, article: Dict, index: int) -> str:
        title = article.get("title", "No Title")
        source = article.get("source", "Unknown Source")
        description = article.get("description", "")
        url = article.get("url", "")
        published = article.get("publishedAt", "")

        if published:
            try:
                dt = datetime.strptime(published[:25], "%a, %d %b %Y %H:%M:%S")
                published = dt.strftime("%B %d, %Y %I:%M %p")
            except:
                pass

        description = description[:200] + "..." if len(description) > 200 else description
        description = re.sub('<[^<]+?>', '', description)

        formatted = f"📰 *{title}*\n"
        if description:
            formatted += f"{description}\n"
        formatted += f"Source: {source} | {published}\n"
        formatted += f"🔗 [Read More]({url})"

        return formatted
