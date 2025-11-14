"""
Tests for MCP server.
"""

import pytest
import asyncio
from mcp_server.server import AITechCompanionServer


class TestAITechCompanionServer:
    """Test MCP server."""

    @pytest.fixture
    def server(self):
        """Create server instance."""
        return AITechCompanionServer()

    def test_server_initialization(self, server):
        """Test server initializes correctly."""
        assert server.app is not None
        assert server.db is not None
        assert server.news_aggregator is not None
        assert server.news_summarizer is not None
        assert server.tool_recommender is not None

    @pytest.mark.asyncio
    async def test_handle_get_daily_news(self, server):
        """Test get_daily_news handler."""
        result = await server._handle_get_daily_news({'format': 'short'})

        assert isinstance(result, list)
        assert len(result) > 0
        assert result[0].type == 'text'

    @pytest.mark.asyncio
    async def test_handle_recommend_ai_tools(self, server):
        """Test recommend_ai_tools handler."""
        result = await server._handle_recommend_ai_tools({
            'task_description': 'remove background from images',
            'max_results': 3
        })

        assert isinstance(result, list)
        assert len(result) > 0
        assert result[0].type == 'text'
        assert 'remove' in result[0].text.lower() or 'image' in result[0].text.lower()

    @pytest.mark.asyncio
    async def test_handle_recommend_ai_tools_no_task(self, server):
        """Test recommend_ai_tools with no task description."""
        result = await server._handle_recommend_ai_tools({})

        assert isinstance(result, list)
        assert 'error' in result[0].text.lower() or 'required' in result[0].text.lower()

    @pytest.mark.asyncio
    async def test_handle_get_news_categories(self, server):
        """Test get_news_categories handler."""
        result = await server._handle_get_news_categories({})

        assert isinstance(result, list)
        assert len(result) > 0
        assert result[0].type == 'text'
        assert 'Categories' in result[0].text or 'category' in result[0].text.lower()

    @pytest.mark.asyncio
    async def test_handle_list_previous_queries(self, server):
        """Test list_previous_queries handler."""
        # First, make a recommendation to have something in history
        await server._handle_recommend_ai_tools({
            'task_description': 'test query',
            'max_results': 1
        })

        # Now list queries
        result = await server._handle_list_previous_queries({'limit': 10})

        assert isinstance(result, list)
        assert len(result) > 0
        assert result[0].type == 'text'

    @pytest.mark.asyncio
    async def test_handle_search_news(self, server):
        """Test search_news handler."""
        result = await server._handle_search_news({'days': 7})

        assert isinstance(result, list)
        assert len(result) > 0
        assert result[0].type == 'text'
