"""
AI Tech Daily Companion MCP Server
A Model Context Protocol server for daily AI and tech news updates and AI tool recommendations.
"""

__version__ = "1.0.0"
__author__ = "AI Tech Daily Companion Team"

from .server import AITechCompanionServer, main
from .db import Database, get_db
from .news import NewsAggregator, NewsSummarizer
from .tool_recommender import AIToolRecommender
from .scheduler import NewsScheduler, get_scheduler, start_scheduler

__all__ = [
    'AITechCompanionServer',
    'main',
    'Database',
    'get_db',
    'NewsAggregator',
    'NewsSummarizer',
    'AIToolRecommender',
    'NewsScheduler',
    'get_scheduler',
    'start_scheduler'
]
