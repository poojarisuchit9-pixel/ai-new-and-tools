"""
AI Tool Recommender module.
Discovers and recommends free AI tools based on task descriptions.
"""

import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any, Optional
import logging
import re
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Predefined tool database - in production would scrape from web sources
TOOL_DATABASE = {
    'image': [
        {
            'name': 'Remove.bg',
            'description': 'AI-powered background removal tool',
            'url': 'https://www.remove.bg',
            'category': 'Image Editing',
            'pricing': 'Free tier: 50 images/month | Paid: from $9/month',
            'capability_score': 95,
            'features': ['Automatic background removal', 'High-quality results', 'API available', 'Bulk processing'],
            'pros': ['Very accurate', 'Fast processing', 'Easy to use', 'Good free tier'],
            'cons': ['Limited free credits', 'Premium features are paid']
        },
        {
            'name': 'Canva AI',
            'description': 'AI-powered design and image editing platform',
            'url': 'https://www.canva.com',
            'category': 'Image Creation',
            'pricing': 'Free tier available | Pro: $12.99/month',
            'capability_score': 90,
            'features': ['AI image generation', 'Background removal', 'Magic resize', 'Templates'],
            'pros': ['Comprehensive tool suite', 'User-friendly', 'Extensive templates'],
            'cons': ['Some features require Pro', 'Can be slow during peak times']
        },
        {
            'name': 'Photopea',
            'description': 'Free online photo editor with AI features',
            'url': 'https://www.photopea.com',
            'category': 'Image Editing',
            'pricing': '100% Free (ad-supported) | Premium: $5/month (no ads)',
            'capability_score': 85,
            'features': ['PSD support', 'Layer editing', 'AI enhance', 'Filters'],
            'pros': ['Completely free', 'Photoshop-like interface', 'No account required'],
            'cons': ['Ads in free version', 'Learning curve for beginners']
        }
    ],
    'presentation': [
        {
            'name': 'Gamma',
            'description': 'AI-powered presentation generator',
            'url': 'https://gamma.app',
            'category': 'Productivity',
            'pricing': 'Free tier: 400 AI credits | Plus: $8/month',
            'capability_score': 92,
            'features': ['AI slide generation', 'Beautiful templates', 'Collaboration', 'Export to PDF/PPT'],
            'pros': ['Creates presentations in minutes', 'Modern designs', 'Easy to use'],
            'cons': ['Limited free credits', 'Less customization than traditional tools']
        },
        {
            'name': 'Beautiful.ai',
            'description': 'AI-powered presentation software with smart templates',
            'url': 'https://www.beautiful.ai',
            'category': 'Productivity',
            'pricing': 'Free tier available | Pro: $12/month',
            'capability_score': 88,
            'features': ['Smart templates', 'Auto-formatting', 'Team collaboration', 'Analytics'],
            'pros': ['Intelligent design suggestions', 'Professional templates'],
            'cons': ['Limited templates in free tier', 'Export restrictions on free plan']
        }
    ],
    'code': [
        {
            'name': 'GitHub Copilot',
            'description': 'AI pair programmer powered by OpenAI Codex',
            'url': 'https://github.com/features/copilot',
            'category': 'Developer Tools',
            'pricing': 'Free for students/OSS | Individual: $10/month',
            'capability_score': 95,
            'features': ['Code completion', 'Multi-language support', 'Context-aware suggestions', 'IDE integration'],
            'pros': ['Highly accurate', 'Fast', 'IDE integration', 'Free for verified students'],
            'cons': ['Requires subscription', 'Needs internet connection']
        },
        {
            'name': 'Tabnine',
            'description': 'AI code completion tool',
            'url': 'https://www.tabnine.com',
            'category': 'Developer Tools',
            'pricing': 'Free tier available | Pro: $12/month',
            'capability_score': 85,
            'features': ['Code completion', 'Private mode', 'Team training', 'Multi-IDE support'],
            'pros': ['Works offline', 'Privacy-focused', 'Good free tier'],
            'cons': ['Less powerful than Copilot', 'Some features require Pro']
        },
        {
            'name': 'Codeium',
            'description': 'Free AI-powered code acceleration toolkit',
            'url': 'https://codeium.com',
            'category': 'Developer Tools',
            'pricing': '100% Free for individuals',
            'capability_score': 87,
            'features': ['Code completion', 'Chat interface', '70+ languages', 'IDE plugins'],
            'pros': ['Completely free', 'Fast', 'Good accuracy', 'No telemetry'],
            'cons': ['Smaller model than competitors']
        }
    ],
    'audio': [
        {
            'name': 'ElevenLabs',
            'description': 'AI voice generation and cloning',
            'url': 'https://elevenlabs.io',
            'category': 'Audio',
            'pricing': 'Free: 10k chars/month | Starter: $5/month',
            'capability_score': 94,
            'features': ['Voice cloning', 'Multi-language', 'Emotion control', 'API access'],
            'pros': ['Natural-sounding voices', 'Voice cloning', 'API available'],
            'cons': ['Limited free tier', 'Can be expensive at scale']
        }
    ],
    'writing': [
        {
            'name': 'Grammarly',
            'description': 'AI writing assistant',
            'url': 'https://www.grammarly.com',
            'category': 'Productivity',
            'pricing': 'Free tier available | Premium: $12/month',
            'capability_score': 90,
            'features': ['Grammar checking', 'Style suggestions', 'Plagiarism detection', 'Tone detection'],
            'pros': ['Comprehensive checks', 'Browser extension', 'Works everywhere'],
            'cons': ['Premium features are paid', 'Can be intrusive']
        }
    ],
    'research': [
        {
            'name': 'Perplexity AI',
            'description': 'AI-powered research and answer engine',
            'url': 'https://www.perplexity.ai',
            'category': 'Research',
            'pricing': 'Free tier available | Pro: $20/month',
            'capability_score': 92,
            'features': ['AI search', 'Source citations', 'Follow-up questions', 'Multi-modal search'],
            'pros': ['Accurate answers', 'Shows sources', 'Good free tier'],
            'cons': ['Pro features require subscription']
        }
    ],
    'video': [
        {
            'name': 'Runway ML',
            'description': 'AI-powered video editing and generation',
            'url': 'https://runwayml.com',
            'category': 'Video',
            'pricing': 'Free tier: 125 credits | Standard: $12/month',
            'capability_score': 93,
            'features': ['Video generation', 'Background removal', 'Object removal', 'Motion tracking'],
            'pros': ['Powerful features', 'User-friendly', 'Cutting-edge AI'],
            'cons': ['Limited free credits', 'Can be slow']
        }
    ]
}


class TaskAnalyzer:
    """Analyzes task descriptions to determine intent and category."""

    CATEGORY_KEYWORDS = {
        'image': ['image', 'photo', 'picture', 'background', 'edit', 'design', 'graphic', 'visual', 'logo', 'icon'],
        'presentation': ['presentation', 'slide', 'deck', 'pitch', 'slideshow', 'powerpoint', 'keynote'],
        'code': ['code', 'programming', 'development', 'debug', 'ide', 'autocomplete', 'refactor', 'function'],
        'audio': ['audio', 'voice', 'speech', 'sound', 'music', 'podcast', 'narration'],
        'writing': ['write', 'writing', 'grammar', 'content', 'article', 'blog', 'copy', 'text'],
        'research': ['research', 'search', 'find', 'information', 'study', 'analyze', 'data'],
        'video': ['video', 'movie', 'clip', 'footage', 'animation', 'film', 'edit'],
        'productivity': ['task', 'productivity', 'organize', 'schedule', 'plan', 'manage', 'workflow']
    }

    def analyze_task(self, task_description: str) -> Dict[str, Any]:
        """Analyze task description and determine relevant categories."""
        task_lower = task_description.lower()

        # Score each category
        category_scores = {}
        for category, keywords in self.CATEGORY_KEYWORDS.items():
            score = sum(1 for keyword in keywords if keyword in task_lower)
            if score > 0:
                category_scores[category] = score

        # Sort by score
        sorted_categories = sorted(category_scores.items(), key=lambda x: x[1], reverse=True)

        return {
            'primary_category': sorted_categories[0][0] if sorted_categories else 'general',
            'all_categories': [cat for cat, score in sorted_categories],
            'confidence': sorted_categories[0][1] if sorted_categories else 0
        }


class AIToolRecommender:
    """Recommends AI tools based on task descriptions."""

    def __init__(self):
        self.analyzer = TaskAnalyzer()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

    def recommend_tools(self, task_description: str, max_results: int = 5) -> Dict[str, Any]:
        """Recommend AI tools based on task description."""
        logger.info(f"Analyzing task: {task_description}")

        # Analyze task
        analysis = self.analyzer.analyze_task(task_description)
        primary_category = analysis['primary_category']

        logger.info(f"Primary category: {primary_category}")

        # Get tools from database
        tools = []
        if primary_category in TOOL_DATABASE:
            tools = TOOL_DATABASE[primary_category][:max_results]

        # Also check secondary categories
        for category in analysis['all_categories'][1:3]:  # Check up to 2 more categories
            if category in TOOL_DATABASE and len(tools) < max_results:
                additional_tools = TOOL_DATABASE[category][:max_results - len(tools)]
                tools.extend(additional_tools)

        # Sort by capability score
        tools.sort(key=lambda x: x['capability_score'], reverse=True)

        # Format results
        results = {
            'task': task_description,
            'analysis': analysis,
            'recommended_tool': tools[0] if tools else None,
            'alternatives': tools[1:] if len(tools) > 1 else [],
            'total_found': len(tools),
            'timestamp': datetime.now().isoformat()
        }

        return results

    def search_web_for_tools(self, query: str, sources: List[str] = None) -> List[Dict[str, Any]]:
        """Search the web for AI tools (uses predefined sources)."""
        if sources is None:
            sources = [
                'https://theresanaiforthat.com',
                'https://www.futuretools.io',
                'https://github.com/steven2358/awesome-generative-ai'
            ]

        discovered_tools = []

        for source_url in sources:
            try:
                logger.info(f"Searching {source_url} for tools")
                # In production, this would scrape the websites
                # For now, we use our predefined database
            except Exception as e:
                logger.error(f"Error searching {source_url}: {e}")

        return discovered_tools

    def format_recommendation(self, recommendation: Dict[str, Any]) -> str:
        """Format recommendation as readable text."""
        lines = ["# AI Tool Recommendation\n"]

        lines.append(f"**Your Task:** {recommendation['task']}\n")
        lines.append(f"**Category:** {recommendation['analysis']['primary_category']}\n")

        recommended = recommendation.get('recommended_tool')
        if recommended:
            lines.append("## Recommended Tool\n")
            lines.append(f"### {recommended['name']}")
            lines.append(f"**Description:** {recommended['description']}")
            lines.append(f"**URL:** {recommended['url']}")
            lines.append(f"**Pricing:** {recommended['pricing']}")
            lines.append(f"**Capability Score:** {recommended['capability_score']}/100\n")

            lines.append("**Features:**")
            for feature in recommended['features']:
                lines.append(f"  • {feature}")

            lines.append("\n**Pros:**")
            for pro in recommended['pros']:
                lines.append(f"  ✓ {pro}")

            lines.append("\n**Cons:**")
            for con in recommended['cons']:
                lines.append(f"  ✗ {con}")

        alternatives = recommendation.get('alternatives', [])
        if alternatives:
            lines.append("\n## Alternative Tools\n")
            for i, alt in enumerate(alternatives, 1):
                lines.append(f"### {i}. {alt['name']}")
                lines.append(f"   {alt['description']}")
                lines.append(f"   **URL:** {alt['url']}")
                lines.append(f"   **Pricing:** {alt['pricing']}")
                lines.append(f"   **Score:** {alt['capability_score']}/100\n")

        return '\n'.join(lines)

    def get_tools_by_category(self, category: str) -> List[Dict[str, Any]]:
        """Get all tools in a specific category."""
        return TOOL_DATABASE.get(category, [])

    def get_all_categories(self) -> List[str]:
        """Get all available tool categories."""
        return list(TOOL_DATABASE.keys())
