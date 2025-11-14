"""
Tests for AI tool recommender module.
"""

import pytest
from mcp_server.tool_recommender import AIToolRecommender, TaskAnalyzer


class TestTaskAnalyzer:
    """Test TaskAnalyzer class."""

    def test_analyze_image_task(self):
        """Test image task analysis."""
        analyzer = TaskAnalyzer()
        result = analyzer.analyze_task("I want to remove background from images")

        assert result['primary_category'] == 'image'
        assert 'image' in result['all_categories']
        assert result['confidence'] > 0

    def test_analyze_code_task(self):
        """Test code task analysis."""
        analyzer = TaskAnalyzer()
        result = analyzer.analyze_task("Help me with code completion and programming")

        assert result['primary_category'] == 'code'
        assert 'code' in result['all_categories']

    def test_analyze_presentation_task(self):
        """Test presentation task analysis."""
        analyzer = TaskAnalyzer()
        result = analyzer.analyze_task("Create a pitch deck presentation")

        assert result['primary_category'] == 'presentation'

    def test_analyze_generic_task(self):
        """Test generic task analysis."""
        analyzer = TaskAnalyzer()
        result = analyzer.analyze_task("random unrelated text")

        assert 'primary_category' in result
        assert 'all_categories' in result


class TestAIToolRecommender:
    """Test AIToolRecommender class."""

    def test_recommend_tools_image(self):
        """Test tool recommendation for image task."""
        recommender = AIToolRecommender()
        result = recommender.recommend_tools("remove background from images")

        assert 'task' in result
        assert 'analysis' in result
        assert 'recommended_tool' in result
        assert result['task'] == "remove background from images"

    def test_recommend_tools_code(self):
        """Test tool recommendation for code task."""
        recommender = AIToolRecommender()
        result = recommender.recommend_tools("code completion for programming")

        assert result['analysis']['primary_category'] == 'code'
        assert result['recommended_tool'] is not None

    def test_recommend_tools_max_results(self):
        """Test max results parameter."""
        recommender = AIToolRecommender()
        result = recommender.recommend_tools("image editing", max_results=2)

        total_tools = 1 if result['recommended_tool'] else 0
        total_tools += len(result.get('alternatives', []))
        assert total_tools <= 2

    def test_format_recommendation(self):
        """Test recommendation formatting."""
        recommender = AIToolRecommender()
        recommendation = {
            'task': 'Test task',
            'analysis': {'primary_category': 'image'},
            'recommended_tool': {
                'name': 'Test Tool',
                'description': 'Test description',
                'url': 'https://test.com',
                'pricing': 'Free',
                'capability_score': 90,
                'features': ['Feature 1'],
                'pros': ['Pro 1'],
                'cons': ['Con 1']
            },
            'alternatives': []
        }

        formatted = recommender.format_recommendation(recommendation)

        assert isinstance(formatted, str)
        assert 'Test Tool' in formatted
        assert 'Test task' in formatted

    def test_get_tools_by_category(self):
        """Test getting tools by category."""
        recommender = AIToolRecommender()
        tools = recommender.get_tools_by_category('image')

        assert isinstance(tools, list)
        assert all('name' in tool for tool in tools)

    def test_get_all_categories(self):
        """Test getting all categories."""
        recommender = AIToolRecommender()
        categories = recommender.get_all_categories()

        assert isinstance(categories, list)
        assert 'image' in categories
        assert 'code' in categories
