# AI Tech Daily Companion - MCP Server

A comprehensive Model Context Protocol (MCP) server that provides daily AI and tech news updates, AI tool recommendations, and intelligent categorization.

## Features

### 1. Daily AI + Tech News Updater

- **Automated News Aggregation**: Fetches news from reputable sources including:
  - The Verge (AI section)
  - TechCrunch (AI & Startups)
  - GitHub Blog
  - OpenAI Blog
  - Anthropic News
  - Google DeepMind Blog
  - HuggingFace Blog

- **Intelligent Categorization**:
  - AI Research
  - AI Product Launches
  - Developer Tools
  - Hardware
  - Tech Regulation

- **Multiple Summary Formats**:
  - Short bullet summaries
  - Detailed long-form summaries
  - Top 5 stories
  - Trending keyword extraction

- **Automated Scheduling**: Daily updates at 8:00 AM (configurable)
- **Local Storage**: SQLite database for 14-day history

### 2. Task-Based Free AI Tool Recommender

- **Natural Language Queries**: Ask in plain English
  - "I want to remove background from images"
  - "Recommend tools to create pitch decks"
  - "Help me with code completion"

- **Comprehensive Tool Database** covering:
  - Image editing & creation
  - Audio/voice generation
  - Code completion & development
  - Productivity & presentations
  - Research & writing
  - Video editing

- **Detailed Recommendations Include**:
  - Tool descriptions
  - URLs
  - Pricing information
  - Capability scores
  - Features, pros, and cons
  - Alternative options

- **Query History**: Track previous searches

### 3. MCP Server Integration

Fully compliant MCP server with 8 powerful tools:

1. `get_daily_news` - Get today's AI and tech news
2. `update_news_now` - Force immediate news refresh
3. `recommend_ai_tools` - Get AI tool recommendations
4. `list_previous_queries` - View query history
5. `get_news_categories` - List available categories
6. `get_scheduler_status` - Check scheduler status
7. `get_trending_keywords` - Analyze trending topics
8. `search_news` - Search news by category/timeframe

## Installation

### Prerequisites

- Python 3.10 or higher
- pip package manager

### Setup

1. **Clone or navigate to the repository**:
   ```bash
   cd ai-tech-daily-companion
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Running the MCP Server

#### Option 1: Using the run script

```bash
chmod +x run.sh
./run.sh
```

#### Option 2: Direct Python execution

```bash
python -m mcp_server.server
```

#### Option 3: As a Python module

```python
import asyncio
from mcp_server import main

asyncio.run(main())
```

### Using with MCP Clients

The server runs via stdio and can be integrated with any MCP-compatible client (e.g., Claude Desktop, custom MCP clients).

#### Example MCP Client Configuration

Add to your MCP client configuration:

```json
{
  "mcpServers": {
    "ai-tech-companion": {
      "command": "python",
      "args": ["-m", "mcp_server.server"],
      "cwd": "/path/to/ai-tech-daily-companion"
    }
  }
}
```

### Available Tools

#### 1. get_daily_news

Get today's AI and tech news with customizable formatting.

**Parameters**:
- `format` (optional): "short", "full", "top5", or "all" (default: "all")
- `category` (optional): Filter by specific category

**Example**:
```json
{
  "format": "top5",
  "category": "AI Research"
}
```

#### 2. update_news_now

Force an immediate refresh of news from all sources.

**Parameters**: None

**Returns**: Status update with article counts

#### 3. recommend_ai_tools

Get AI tool recommendations based on task description.

**Parameters**:
- `task_description` (required): Natural language description of your task
- `max_results` (optional): Maximum number of recommendations (default: 5)

**Example**:
```json
{
  "task_description": "I need to remove backgrounds from product images",
  "max_results": 3
}
```

#### 4. list_previous_queries

View history of previous tool recommendation queries.

**Parameters**:
- `limit` (optional): Maximum number of queries to return (default: 20)

#### 5. get_news_categories

List all available news categories with descriptions.

**Parameters**: None

#### 6. get_scheduler_status

Check the status of the automated news scheduler.

**Parameters**: None

**Returns**: Scheduler status, next run time, and active jobs

#### 7. get_trending_keywords

Analyze and extract trending keywords from recent articles.

**Parameters**:
- `days` (optional): Number of days to analyze (default: 7)
- `top_n` (optional): Number of keywords to return (default: 10)

#### 8. search_news

Search news articles by category and timeframe.

**Parameters**:
- `category` (optional): Category to filter by
- `days` (optional): Number of days to search back (default: 7)

## Project Structure

```
ai-tech-daily-companion/
│
├── mcp_server/
│   ├── __init__.py         # Package initialization
│   ├── server.py           # MCP server implementation
│   ├── news.py             # News aggregation and summarization
│   ├── tool_recommender.py # AI tool recommendation engine
│   ├── scheduler.py        # Automated scheduling
│   ├── db.py               # Database operations
│   └── utils.py            # Utility functions
│
├── data/
│   ├── news/               # News data storage
│   ├── tool_queries/       # Tool query history
│   └── companion.db        # SQLite database (auto-created)
│
├── tests/
│   ├── __init__.py
│   ├── test_news.py        # News module tests
│   ├── test_tools.py       # Tool recommender tests
│   └── test_server.py      # Server tests
│
├── requirements.txt        # Python dependencies
├── README.md              # This file
└── run.sh                 # Launch script
```

## Configuration

### Scheduler Configuration

By default, the scheduler runs daily at 8:00 AM. To change this:

```python
from mcp_server.scheduler import start_scheduler

# Update at 6:30 AM instead
scheduler = start_scheduler(update_hour=6, update_minute=30)
```

### Database Location

By default, the database is stored at `data/companion.db`. To change:

```python
from mcp_server.db import Database

db = Database(db_path="custom/path/to/database.db")
```

## Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=mcp_server

# Run specific test file
pytest tests/test_news.py

# Run with verbose output
pytest -v
```

### Code Style

The project uses:
- **Black** for code formatting
- **Flake8** for linting
- **MyPy** for type checking

```bash
# Format code
black mcp_server/

# Lint code
flake8 mcp_server/

# Type check
mypy mcp_server/
```

## Architecture

### Database Schema

**news_articles**:
- Article metadata, content, and categorization
- Automatic timestamping
- Keyword storage

**news_categories**:
- Predefined category definitions
- Category descriptions

**tool_queries**:
- User query history
- Recommendation results

**ai_tools**:
- Tool database with features, pricing, scores
- Categorization and capability metrics

### Scheduler Architecture

- Uses APScheduler for reliable background task execution
- Runs daily updates and cleanup jobs
- Configurable timing and intervals

### News Aggregation Pipeline

1. **Fetch**: Web scraping from multiple sources
2. **Extract**: HTML parsing and content extraction
3. **Analyze**: Keyword extraction and categorization
4. **Summarize**: Multiple summary format generation
5. **Store**: SQLite persistence with metadata

### Tool Recommendation Engine

1. **Analyze**: Natural language task analysis
2. **Categorize**: Intent detection and category mapping
3. **Match**: Database lookup with scoring
4. **Rank**: Capability-based ranking
5. **Format**: User-friendly presentation

## Troubleshooting

### Server won't start

**Issue**: Import errors or missing dependencies

**Solution**:
```bash
pip install -r requirements.txt --upgrade
```

### No news articles fetched

**Issue**: Network connectivity or website changes

**Solution**:
1. Check internet connection
2. Try manual update: Use `update_news_now` tool
3. Check logs for specific errors

### Database errors

**Issue**: Corrupted or locked database

**Solution**:
```bash
# Backup and recreate database
mv data/companion.db data/companion.db.backup
# Server will auto-create new database on next run
```

### Scheduler not running

**Issue**: Scheduler fails to start

**Solution**:
- Check logs for specific errors
- Verify Python version (3.10+ required)
- Ensure APScheduler is installed correctly

## Performance

- **News fetching**: ~5-10 seconds for all sources
- **Database queries**: <100ms typical
- **Tool recommendations**: <1 second
- **Memory usage**: ~50-100MB typical
- **Storage**: ~10-50MB for 14 days of news

## Security & Privacy

- **No external API calls** for tool recommendations (uses local database)
- **No user tracking** or telemetry
- **Local storage only** - all data stays on your machine
- **No authentication required** - runs locally

## Future Enhancements

Potential features for future versions:
- RSS feed integration
- Email digest notifications
- Customizable news sources
- Web-based tool discovery
- Multi-language support
- Export to PDF/HTML
- Custom category creation

## Contributing

Contributions are welcome! Areas for improvement:
- Additional news sources
- More AI tools in the database
- Enhanced summarization algorithms
- Better keyword extraction
- UI/web interface

## License

This project is open source and available under the MIT License.

## Support

For issues, questions, or feature requests:
1. Check this README
2. Review the code documentation
3. Check logs in the console output
4. Open an issue on the repository

## Acknowledgments

- Built with the Model Context Protocol (MCP)
- Uses BeautifulSoup4 for web scraping
- APScheduler for task scheduling
- SQLite for data persistence

---

**Version**: 1.0.0
**Last Updated**: 2025-11-14
**Python Version**: 3.10+
