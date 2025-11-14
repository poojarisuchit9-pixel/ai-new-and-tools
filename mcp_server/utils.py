"""
Utility functions for the MCP server.
"""

import json
import logging
from typing import Any, Dict, List
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def format_timestamp(timestamp: str = None) -> str:
    """Format a timestamp for display."""
    if timestamp is None:
        timestamp = datetime.now().isoformat()

    try:
        dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        return dt.strftime('%Y-%m-%d %H:%M:%S')
    except:
        return timestamp


def sanitize_text(text: str, max_length: int = None) -> str:
    """Sanitize text by removing extra whitespace and optionally truncating."""
    if not text:
        return ""

    # Remove extra whitespace
    text = ' '.join(text.split())

    # Truncate if needed
    if max_length and len(text) > max_length:
        text = text[:max_length - 3] + '...'

    return text


def parse_keywords(keywords: Any) -> List[str]:
    """Parse keywords from various formats."""
    if isinstance(keywords, list):
        return keywords
    elif isinstance(keywords, str):
        try:
            return json.loads(keywords)
        except:
            return keywords.split(',')
    return []


def create_error_response(error: str, details: str = None) -> Dict[str, Any]:
    """Create a standardized error response."""
    response = {
        'error': error,
        'timestamp': datetime.now().isoformat()
    }
    if details:
        response['details'] = details
    return response


def create_success_response(data: Any, message: str = None) -> Dict[str, Any]:
    """Create a standardized success response."""
    response = {
        'success': True,
        'data': data,
        'timestamp': datetime.now().isoformat()
    }
    if message:
        response['message'] = message
    return response


def validate_category(category: str, valid_categories: List[str]) -> bool:
    """Validate if a category is in the list of valid categories."""
    return category.lower() in [c.lower() for c in valid_categories]


def truncate_list(items: List[Any], max_items: int = 10) -> List[Any]:
    """Truncate a list to a maximum number of items."""
    return items[:max_items] if len(items) > max_items else items


def format_article_for_display(article: Dict[str, Any]) -> str:
    """Format a single article for display."""
    lines = []
    lines.append(f"**{article.get('title', 'No title')}**")
    lines.append(f"Source: {article.get('source', 'Unknown')}")
    lines.append(f"Category: {article.get('category', 'Unknown')}")

    summary = article.get('summary', '')
    if summary:
        lines.append(f"Summary: {sanitize_text(summary, 200)}")

    url = article.get('url', '')
    if url:
        lines.append(f"URL: {url}")

    created_at = article.get('created_at', '')
    if created_at:
        lines.append(f"Published: {format_timestamp(created_at)}")

    return '\n'.join(lines)


def format_tool_for_display(tool: Dict[str, Any]) -> str:
    """Format a single tool for display."""
    lines = []
    lines.append(f"### {tool.get('name', 'Unknown Tool')}")
    lines.append(f"**Description:** {tool.get('description', 'No description')}")
    lines.append(f"**URL:** {tool.get('url', 'N/A')}")
    lines.append(f"**Category:** {tool.get('category', 'Unknown')}")
    lines.append(f"**Pricing:** {tool.get('pricing', 'Unknown')}")
    lines.append(f"**Capability Score:** {tool.get('capability_score', 0)}/100")

    features = tool.get('features', [])
    if isinstance(features, str):
        features = parse_keywords(features)
    if features:
        lines.append("\n**Features:**")
        for feature in features:
            lines.append(f"  • {feature}")

    return '\n'.join(lines)


def merge_dicts(*dicts: Dict[str, Any]) -> Dict[str, Any]:
    """Merge multiple dictionaries."""
    result = {}
    for d in dicts:
        if d:
            result.update(d)
    return result


def safe_get(dictionary: Dict[str, Any], key: str, default: Any = None) -> Any:
    """Safely get a value from a dictionary."""
    try:
        return dictionary.get(key, default)
    except:
        return default


def log_function_call(func_name: str, args: Dict[str, Any] = None):
    """Log a function call with its arguments."""
    if args:
        logger.info(f"Calling {func_name} with args: {args}")
    else:
        logger.info(f"Calling {func_name}")


def format_news_summary(articles: List[Dict[str, Any]], style: str = 'short') -> str:
    """Format news articles into a summary."""
    if not articles:
        return "No news articles available."

    if style == 'short':
        lines = ["# Latest News (Short Summary)\n"]
        for article in articles[:10]:
            lines.append(f"• {article.get('title', 'No title')} - {article.get('source', 'Unknown')}")
        return '\n'.join(lines)

    elif style == 'full':
        lines = ["# Latest News (Full Summary)\n"]
        for i, article in enumerate(articles[:15], 1):
            lines.append(f"\n## {i}. {article.get('title', 'No title')}")
            lines.append(f"**Source:** {article.get('source', 'Unknown')}")
            lines.append(f"**Category:** {article.get('category', 'Unknown')}")
            summary = article.get('summary', '')
            if summary:
                lines.append(f"**Summary:** {sanitize_text(summary, 300)}")
            url = article.get('url', '')
            if url:
                lines.append(f"**Link:** {url}")
        return '\n'.join(lines)

    return "Invalid style specified."


def get_category_emoji(category: str) -> str:
    """Get an emoji for a category."""
    emoji_map = {
        'AI Research': '🔬',
        'AI Product Launches': '🚀',
        'Developer Tools': '🛠️',
        'Hardware': '💻',
        'Tech Regulation': '⚖️',
        'Image Editing': '🖼️',
        'Image Creation': '🎨',
        'Productivity': '📊',
        'Audio': '🎵',
        'Video': '🎬',
        'Research': '📚',
        'Developer Tools': '👨‍💻'
    }
    return emoji_map.get(category, '📌')
