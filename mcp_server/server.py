"""
MCP Server for AI Tech Daily Companion.
Implements the Model Context Protocol with tools for news and AI tool recommendations.
"""

import asyncio
import json
import logging
from typing import Any, Dict, List, Optional
from datetime import datetime

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent, ImageContent, EmbeddedResource

from .db import get_db
from .news import NewsAggregator, NewsSummarizer
from .tool_recommender import AIToolRecommender
from .scheduler import get_scheduler, start_scheduler
from .utils import (
    create_success_response,
    create_error_response,
    format_news_summary,
    log_function_call
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AITechCompanionServer:
    """MCP Server for AI Tech Daily Companion."""

    def __init__(self):
        """Initialize the MCP server."""
        self.app = Server("ai-tech-companion")
        self.db = get_db()
        self.news_aggregator = NewsAggregator()
        self.news_summarizer = NewsSummarizer()
        self.tool_recommender = AIToolRecommender()
        self.scheduler = None

        # Register all tools
        self._register_tools()

    def _register_tools(self):
        """Register all MCP tools."""

        @self.app.list_tools()
        async def list_tools() -> List[Tool]:
            """List all available tools."""
            return [
                Tool(
                    name="get_daily_news",
                    description="Get today's AI and tech news with summaries in various formats",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "format": {
                                "type": "string",
                                "enum": ["short", "full", "top5", "all"],
                                "description": "Summary format: 'short' (bullet points), 'full' (detailed), 'top5' (top 5 stories), 'all' (complete package)",
                                "default": "all"
                            },
                            "category": {
                                "type": "string",
                                "description": "Filter by category (optional): 'AI Research', 'AI Product Launches', 'Developer Tools', 'Hardware', 'Tech Regulation'"
                            }
                        }
                    }
                ),
                Tool(
                    name="update_news_now",
                    description="Force an immediate refresh of news from all sources",
                    inputSchema={
                        "type": "object",
                        "properties": {}
                    }
                ),
                Tool(
                    name="recommend_ai_tools",
                    description="Recommend free AI tools based on a task description",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "task_description": {
                                "type": "string",
                                "description": "Description of the task you want to accomplish (e.g., 'remove background from images', 'create pitch decks')"
                            },
                            "max_results": {
                                "type": "integer",
                                "description": "Maximum number of tool recommendations to return",
                                "default": 5
                            }
                        },
                        "required": ["task_description"]
                    }
                ),
                Tool(
                    name="list_previous_queries",
                    description="List previous AI tool recommendation queries",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "limit": {
                                "type": "integer",
                                "description": "Maximum number of queries to return",
                                "default": 20
                            }
                        }
                    }
                ),
                Tool(
                    name="get_news_categories",
                    description="Get all available news categories and their descriptions",
                    inputSchema={
                        "type": "object",
                        "properties": {}
                    }
                ),
                Tool(
                    name="get_scheduler_status",
                    description="Get the status of the automated news scheduler",
                    inputSchema={
                        "type": "object",
                        "properties": {}
                    }
                ),
                Tool(
                    name="get_trending_keywords",
                    description="Get trending keywords from recent news articles",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "days": {
                                "type": "integer",
                                "description": "Number of days to analyze",
                                "default": 7
                            },
                            "top_n": {
                                "type": "integer",
                                "description": "Number of top keywords to return",
                                "default": 10
                            }
                        }
                    }
                ),
                Tool(
                    name="search_news",
                    description="Search news articles by keyword or category",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "category": {
                                "type": "string",
                                "description": "Category to filter by"
                            },
                            "days": {
                                "type": "integer",
                                "description": "Number of days to search back",
                                "default": 7
                            }
                        }
                    }
                )
            ]

        @self.app.call_tool()
        async def call_tool(name: str, arguments: Any) -> List[TextContent]:
            """Handle tool calls."""
            try:
                log_function_call(name, arguments)

                if name == "get_daily_news":
                    return await self._handle_get_daily_news(arguments)

                elif name == "update_news_now":
                    return await self._handle_update_news_now(arguments)

                elif name == "recommend_ai_tools":
                    return await self._handle_recommend_ai_tools(arguments)

                elif name == "list_previous_queries":
                    return await self._handle_list_previous_queries(arguments)

                elif name == "get_news_categories":
                    return await self._handle_get_news_categories(arguments)

                elif name == "get_scheduler_status":
                    return await self._handle_get_scheduler_status(arguments)

                elif name == "get_trending_keywords":
                    return await self._handle_get_trending_keywords(arguments)

                elif name == "search_news":
                    return await self._handle_search_news(arguments)

                else:
                    return [TextContent(
                        type="text",
                        text=json.dumps(create_error_response(f"Unknown tool: {name}"))
                    )]

            except Exception as e:
                logger.error(f"Error handling tool {name}: {e}", exc_info=True)
                return [TextContent(
                    type="text",
                    text=json.dumps(create_error_response(str(e), details=str(type(e).__name__)))
                )]

    async def _handle_get_daily_news(self, arguments: Dict[str, Any]) -> List[TextContent]:
        """Handle get_daily_news tool call."""
        format_type = arguments.get('format', 'all')
        category = arguments.get('category')

        # Get articles from database
        if category:
            articles = self.db.get_news_by_category(category, days=1)
        else:
            articles = self.db.get_today_news()

        if not articles:
            # If no articles in DB, fetch fresh ones
            logger.info("No articles in database, fetching fresh news")
            fresh_articles = self.news_aggregator.fetch_all_news()
            for article in fresh_articles:
                self.db.save_news_article(article)
            articles = fresh_articles

        # Create news package
        news_package = self.news_summarizer.create_news_package(articles)

        # Format based on requested type
        if format_type == 'short':
            result = news_package['short_summary']
        elif format_type == 'full':
            result = news_package['full_summary']
        elif format_type == 'top5':
            result = news_package['top_5_stories']
        else:  # 'all'
            result = f"{news_package['short_summary']}\n\n{news_package['full_summary']}\n\n{news_package['top_5_stories']}\n\n**Trending Keywords:** {', '.join(news_package['trending_keywords'])}"

        return [TextContent(type="text", text=result)]

    async def _handle_update_news_now(self, arguments: Dict[str, Any]) -> List[TextContent]:
        """Handle update_news_now tool call."""
        logger.info("Forcing immediate news update")

        # Fetch fresh news
        articles = self.news_aggregator.fetch_all_news()

        # Save to database
        saved_count = 0
        for article in articles:
            try:
                self.db.save_news_article(article)
                saved_count += 1
            except Exception as e:
                logger.error(f"Error saving article: {e}")

        result = {
            'status': 'success',
            'articles_fetched': len(articles),
            'articles_saved': saved_count,
            'timestamp': datetime.now().isoformat()
        }

        return [TextContent(
            type="text",
            text=f"News update completed!\n\n**Articles fetched:** {len(articles)}\n**Articles saved:** {saved_count}\n**Timestamp:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )]

    async def _handle_recommend_ai_tools(self, arguments: Dict[str, Any]) -> List[TextContent]:
        """Handle recommend_ai_tools tool call."""
        task_description = arguments.get('task_description', '')
        max_results = arguments.get('max_results', 5)

        if not task_description:
            return [TextContent(
                type="text",
                text=json.dumps(create_error_response("task_description is required"))
            )]

        # Get recommendations
        recommendation = self.tool_recommender.recommend_tools(task_description, max_results)

        # Save query to database
        self.db.save_tool_query(task_description, recommendation.get('alternatives', []))

        # Format recommendation
        formatted = self.tool_recommender.format_recommendation(recommendation)

        return [TextContent(type="text", text=formatted)]

    async def _handle_list_previous_queries(self, arguments: Dict[str, Any]) -> List[TextContent]:
        """Handle list_previous_queries tool call."""
        limit = arguments.get('limit', 20)

        queries = self.db.get_previous_queries(limit)

        if not queries:
            return [TextContent(
                type="text",
                text="No previous queries found."
            )]

        lines = ["# Previous AI Tool Queries\n"]
        for i, query in enumerate(queries, 1):
            created_at = query.get('created_at', '')
            query_text = query.get('query', 'N/A')
            lines.append(f"{i}. **{query_text}** - {created_at}")

        return [TextContent(type="text", text='\n'.join(lines))]

    async def _handle_get_news_categories(self, arguments: Dict[str, Any]) -> List[TextContent]:
        """Handle get_news_categories tool call."""
        categories = self.db.get_all_categories()

        lines = ["# Available News Categories\n"]
        for category in categories:
            name = category.get('name', 'Unknown')
            description = category.get('description', '')
            lines.append(f"## {name}")
            if description:
                lines.append(f"{description}\n")

        return [TextContent(type="text", text='\n'.join(lines))]

    async def _handle_get_scheduler_status(self, arguments: Dict[str, Any]) -> List[TextContent]:
        """Handle get_scheduler_status tool call."""
        if self.scheduler is None:
            return [TextContent(
                type="text",
                text="Scheduler is not running. Start it with the scheduler module."
            )]

        status = self.scheduler.get_status()

        lines = ["# News Scheduler Status\n"]
        lines.append(f"**Status:** {'Running' if status['is_running'] else 'Stopped'}")
        lines.append(f"**Update Time:** {status['update_time']}")
        if status['next_run']:
            lines.append(f"**Next Run:** {status['next_run']}")

        if status['jobs']:
            lines.append("\n**Scheduled Jobs:**")
            for job in status['jobs']:
                lines.append(f"  • {job['name']} - Next run: {job['next_run']}")

        return [TextContent(type="text", text='\n'.join(lines))]

    async def _handle_get_trending_keywords(self, arguments: Dict[str, Any]) -> List[TextContent]:
        """Handle get_trending_keywords tool call."""
        days = arguments.get('days', 7)
        top_n = arguments.get('top_n', 10)

        articles = self.db.get_recent_news(days)

        if not articles:
            return [TextContent(
                type="text",
                text="No articles found for the specified period."
            )]

        keywords = self.news_aggregator.extract_trending_keywords(articles, top_n)

        lines = [f"# Trending Keywords (Last {days} days)\n"]
        for i, keyword in enumerate(keywords, 1):
            lines.append(f"{i}. {keyword}")

        return [TextContent(type="text", text='\n'.join(lines))]

    async def _handle_search_news(self, arguments: Dict[str, Any]) -> List[TextContent]:
        """Handle search_news tool call."""
        category = arguments.get('category')
        days = arguments.get('days', 7)

        if category:
            articles = self.db.get_news_by_category(category, days)
        else:
            articles = self.db.get_recent_news(days)

        if not articles:
            return [TextContent(
                type="text",
                text=f"No articles found for the specified criteria."
            )]

        result = format_news_summary(articles, style='full')
        return [TextContent(type="text", text=result)]

    async def run(self):
        """Run the MCP server."""
        logger.info("Starting AI Tech Daily Companion MCP Server")

        # Start scheduler
        self.scheduler = get_scheduler(update_hour=8, update_minute=0)
        self.scheduler.start()
        logger.info("Scheduler started")

        # Run server
        async with stdio_server() as (read_stream, write_stream):
            await self.app.run(
                read_stream,
                write_stream,
                self.app.create_initialization_options()
            )


async def main():
    """Main entry point."""
    server = AITechCompanionServer()
    await server.run()


if __name__ == "__main__":
    asyncio.run(main())
