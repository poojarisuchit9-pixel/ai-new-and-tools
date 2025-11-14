"""
Tests for news module.
"""

import pytest
from mcp_server.news import NewsAggregator, NewsSummarizer, NewsSource


class TestNewsAggregator:
    """Test NewsAggregator class."""

    def test_extract_keywords(self):
        """Test keyword extraction."""
        aggregator = NewsAggregator()
        text = "Artificial Intelligence and Machine Learning are transforming the tech industry"
        keywords = aggregator.extract_keywords(text, max_keywords=3)

        assert isinstance(keywords, list)
        assert len(keywords) <= 3
        assert all(isinstance(k, str) for k in keywords)

    def test_fetch_url_invalid(self):
        """Test fetching from invalid URL."""
        aggregator = NewsAggregator()
        result = aggregator.fetch_url("https://invalid-url-that-does-not-exist-12345.com")

        assert result is None

    def test_news_source_creation(self):
        """Test NewsSource creation."""
        source = NewsSource("Test Source", "https://test.com", "Test Category")

        assert source.name == "Test Source"
        assert source.url == "https://test.com"
        assert source.category == "Test Category"

    def test_extract_article_data(self):
        """Test article extraction from HTML."""
        aggregator = NewsAggregator()
        html = """
        <article>
            <h2><a href="/article1">Test Article</a></h2>
            <p>This is a test article summary.</p>
        </article>
        """
        source = NewsSource("Test", "https://test.com", "Tech")
        articles = aggregator.extract_article_data(html, source)

        assert isinstance(articles, list)

    def test_generate_short_summary(self):
        """Test short summary generation."""
        aggregator = NewsAggregator()
        articles = [
            {
                'title': 'Test Article 1',
                'source': 'Test Source',
                'category': 'AI Research',
                'summary': 'Test summary'
            }
        ]

        summary = aggregator.generate_short_summary(articles)
        assert isinstance(summary, str)
        assert 'Test Article 1' in summary

    def test_generate_short_summary_empty(self):
        """Test short summary with no articles."""
        aggregator = NewsAggregator()
        summary = aggregator.generate_short_summary([])

        assert summary == "No news articles available."


class TestNewsSummarizer:
    """Test NewsSummarizer class."""

    def test_get_categorized_news(self):
        """Test news categorization."""
        summarizer = NewsSummarizer()
        articles = [
            {'title': 'Article 1', 'category': 'AI Research'},
            {'title': 'Article 2', 'category': 'AI Research'},
            {'title': 'Article 3', 'category': 'Developer Tools'}
        ]

        categorized = summarizer.get_categorized_news(articles)

        assert isinstance(categorized, dict)
        assert 'AI Research' in categorized
        assert 'Developer Tools' in categorized
        assert len(categorized['AI Research']) == 2
        assert len(categorized['Developer Tools']) == 1

    def test_create_news_package(self):
        """Test news package creation."""
        summarizer = NewsSummarizer()
        articles = [
            {
                'title': 'Test Article',
                'source': 'Test Source',
                'category': 'AI Research',
                'summary': 'Test summary',
                'keywords': ['ai', 'tech']
            }
        ]

        package = summarizer.create_news_package(articles)

        assert 'short_summary' in package
        assert 'full_summary' in package
        assert 'top_5_stories' in package
        assert 'trending_keywords' in package
        assert 'categorized' in package
        assert 'total_articles' in package
        assert 'timestamp' in package
        assert package['total_articles'] == 1
