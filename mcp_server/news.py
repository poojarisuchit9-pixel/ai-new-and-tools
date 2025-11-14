"""
News scraper and summarizer module.
Fetches AI and tech news from various sources and generates summaries.
"""

import requests
from bs4 import BeautifulSoup
from datetime import datetime
from typing import List, Dict, Any, Optional
import logging
import re
from collections import Counter
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NewsSource:
    """Represents a news source configuration."""

    def __init__(self, name: str, url: str, category: str):
        self.name = name
        self.url = url
        self.category = category


# Define news sources
NEWS_SOURCES = [
    NewsSource("The Verge AI", "https://www.theverge.com/ai-artificial-intelligence", "AI Research"),
    NewsSource("TechCrunch AI", "https://techcrunch.com/category/artificial-intelligence/", "AI Product Launches"),
    NewsSource("OpenAI Blog", "https://openai.com/blog", "AI Research"),
    NewsSource("Anthropic News", "https://www.anthropic.com/news", "AI Research"),
    NewsSource("GitHub Blog", "https://github.blog/category/engineering/", "Developer Tools"),
    NewsSource("Google DeepMind", "https://deepmind.google/discover/blog/", "AI Research"),
    NewsSource("HuggingFace", "https://huggingface.co/blog", "Developer Tools"),
]


class NewsAggregator:
    """Aggregates and processes news from multiple sources."""

    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

    def fetch_url(self, url: str, timeout: int = 10) -> Optional[str]:
        """Fetch content from a URL."""
        try:
            response = requests.get(url, headers=self.headers, timeout=timeout)
            response.raise_for_status()
            return response.text
        except Exception as e:
            logger.error(f"Error fetching {url}: {e}")
            return None

    def extract_article_data(self, html: str, source: NewsSource) -> List[Dict[str, Any]]:
        """Extract article data from HTML content."""
        articles = []
        soup = BeautifulSoup(html, 'html.parser')

        # Generic article extraction - looks for common patterns
        article_elements = []

        # Try different common article selectors
        selectors = [
            'article',
            '.post',
            '.article',
            '.entry',
            '[class*="article"]',
            '[class*="post"]'
        ]

        for selector in selectors:
            elements = soup.select(selector)
            if elements:
                article_elements = elements[:10]  # Limit to 10 articles
                break

        for element in article_elements:
            try:
                # Extract title
                title_elem = element.find(['h1', 'h2', 'h3', 'h4'])
                if not title_elem:
                    continue

                title = title_elem.get_text(strip=True)

                # Extract link
                link_elem = title_elem.find('a') or element.find('a')
                url = link_elem.get('href', '') if link_elem else ''

                # Make URL absolute if relative
                if url and not url.startswith('http'):
                    from urllib.parse import urljoin
                    url = urljoin(source.url, url)

                # Extract summary/description
                summary = ''
                summary_elem = element.find(['p', '.excerpt', '.summary', '[class*="description"]'])
                if summary_elem:
                    summary = summary_elem.get_text(strip=True)[:500]

                # Extract full text
                paragraphs = element.find_all('p')
                full_text = ' '.join([p.get_text(strip=True) for p in paragraphs[:3]])

                if title and len(title) > 10:
                    articles.append({
                        'title': title,
                        'summary': summary or full_text[:300],
                        'full_text': full_text[:1000],
                        'url': url,
                        'source': source.name,
                        'category': source.category,
                        'keywords': self.extract_keywords(title + ' ' + summary),
                        'created_at': datetime.now().isoformat()
                    })

            except Exception as e:
                logger.warning(f"Error parsing article element: {e}")
                continue

        return articles

    def extract_keywords(self, text: str, max_keywords: int = 5) -> List[str]:
        """Extract keywords from text."""
        # Remove common words
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'be',
            'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
            'would', 'should', 'could', 'may', 'might', 'must', 'can', 'this',
            'that', 'these', 'those', 'it', 'its', 'who', 'what', 'when', 'where',
            'why', 'how', 's', 't', 've', 'll', 're', 'd', 'm'
        }

        # Extract words
        words = re.findall(r'\b[a-z]+\b', text.lower())
        words = [w for w in words if w not in stop_words and len(w) > 3]

        # Count and return most common
        word_counts = Counter(words)
        return [word for word, count in word_counts.most_common(max_keywords)]

    def fetch_news_from_source(self, source: NewsSource) -> List[Dict[str, Any]]:
        """Fetch news from a single source."""
        logger.info(f"Fetching news from {source.name}")
        html = self.fetch_url(source.url)

        if not html:
            return []

        articles = self.extract_article_data(html, source)
        logger.info(f"Extracted {len(articles)} articles from {source.name}")
        return articles

    def fetch_all_news(self) -> List[Dict[str, Any]]:
        """Fetch news from all sources."""
        all_articles = []

        for source in NEWS_SOURCES:
            articles = self.fetch_news_from_source(source)
            all_articles.extend(articles)

        logger.info(f"Total articles fetched: {len(all_articles)}")
        return all_articles

    def generate_short_summary(self, articles: List[Dict[str, Any]]) -> str:
        """Generate a short bullet-point summary of articles."""
        if not articles:
            return "No news articles available."

        summary_lines = ["# Today's AI & Tech News - Short Summary\n"]

        # Group by category
        by_category = {}
        for article in articles[:15]:  # Limit to 15 articles
            category = article.get('category', 'Other')
            if category not in by_category:
                by_category[category] = []
            by_category[category].append(article)

        for category, cat_articles in by_category.items():
            summary_lines.append(f"\n## {category}")
            for article in cat_articles[:5]:  # Top 5 per category
                title = article.get('title', 'No title')
                source = article.get('source', 'Unknown')
                summary_lines.append(f"• {title} ({source})")

        return '\n'.join(summary_lines)

    def generate_full_summary(self, articles: List[Dict[str, Any]]) -> str:
        """Generate a detailed summary with descriptions."""
        if not articles:
            return "No news articles available."

        summary_lines = ["# Today's AI & Tech News - Full Summary\n"]

        # Group by category
        by_category = {}
        for article in articles[:20]:  # Limit to 20 articles
            category = article.get('category', 'Other')
            if category not in by_category:
                by_category[category] = []
            by_category[category].append(article)

        for category, cat_articles in by_category.items():
            summary_lines.append(f"\n## {category}\n")
            for i, article in enumerate(cat_articles[:7], 1):
                title = article.get('title', 'No title')
                source = article.get('source', 'Unknown')
                summary = article.get('summary', 'No summary available')
                url = article.get('url', '')

                summary_lines.append(f"### {i}. {title}")
                summary_lines.append(f"**Source:** {source}")
                summary_lines.append(f"**Summary:** {summary}")
                if url:
                    summary_lines.append(f"**Link:** {url}")
                summary_lines.append("")

        return '\n'.join(summary_lines)

    def generate_top_5_stories(self, articles: List[Dict[str, Any]]) -> str:
        """Generate top 5 stories summary."""
        if not articles:
            return "No news articles available."

        summary_lines = ["# Top 5 AI & Tech Stories Today\n"]

        for i, article in enumerate(articles[:5], 1):
            title = article.get('title', 'No title')
            source = article.get('source', 'Unknown')
            summary = article.get('summary', 'No summary available')
            url = article.get('url', '')
            category = article.get('category', 'Other')

            summary_lines.append(f"## {i}. {title}")
            summary_lines.append(f"**Category:** {category}")
            summary_lines.append(f"**Source:** {source}")
            summary_lines.append(f"**Summary:** {summary}")
            if url:
                summary_lines.append(f"**Link:** {url}")
            summary_lines.append("")

        return '\n'.join(summary_lines)

    def extract_trending_keywords(self, articles: List[Dict[str, Any]], top_n: int = 10) -> List[str]:
        """Extract trending keywords from all articles."""
        all_keywords = []
        for article in articles:
            keywords = article.get('keywords', [])
            if isinstance(keywords, str):
                try:
                    keywords = json.loads(keywords)
                except:
                    keywords = []
            all_keywords.extend(keywords)

        keyword_counts = Counter(all_keywords)
        return [word for word, count in keyword_counts.most_common(top_n)]


class NewsSummarizer:
    """Handles summarization and categorization of news."""

    def __init__(self):
        self.aggregator = NewsAggregator()

    def get_categorized_news(self, articles: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """Group articles by category."""
        categorized = {}

        for article in articles:
            category = article.get('category', 'Other')
            if category not in categorized:
                categorized[category] = []
            categorized[category].append(article)

        return categorized

    def create_news_package(self, articles: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Create a complete news package with all summaries."""
        return {
            'short_summary': self.aggregator.generate_short_summary(articles),
            'full_summary': self.aggregator.generate_full_summary(articles),
            'top_5_stories': self.aggregator.generate_top_5_stories(articles),
            'trending_keywords': self.aggregator.extract_trending_keywords(articles),
            'categorized': self.get_categorized_news(articles),
            'total_articles': len(articles),
            'timestamp': datetime.now().isoformat()
        }
