# AI Tech Daily Companion - Architecture Documentation

## System Overview

The AI Tech Daily Companion is a Model Context Protocol (MCP) server that provides automated news aggregation and AI tool recommendations. It follows a modular, event-driven architecture with local-first data storage.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     MCP Client (Claude, etc.)                │
└───────────────────────────┬─────────────────────────────────┘
                            │ JSON-RPC via stdio
                            │
┌───────────────────────────▼─────────────────────────────────┐
│                    MCP Server (server.py)                    │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  Tool Handlers (8 MCP Tools)                           │ │
│  │  • get_daily_news     • update_news_now                │ │
│  │  • recommend_ai_tools • list_previous_queries          │ │
│  │  • get_news_categories • get_scheduler_status          │ │
│  │  • get_trending_keywords • search_news                 │ │
│  └────────────────────────────────────────────────────────┘ │
└──────┬────────────┬──────────────┬────────────┬─────────────┘
       │            │              │            │
       │            │              │            │
┌──────▼─────┐ ┌───▼──────┐ ┌────▼─────┐ ┌────▼────────┐
│   News     │ │   Tool   │ │  Scheduler│ │  Database   │
│ Aggregator │ │Recommender│ │           │ │   (SQLite)  │
└──────┬─────┘ └──────────┘ └────┬──────┘ └─────────────┘
       │                          │
       │                          │
┌──────▼────────────────────┐    │
│  External News Sources    │    │
│  • TechCrunch             │    │
│  • The Verge              │    │
│  • GitHub Blog            │    │
│  • OpenAI Blog            │    │
│  • Anthropic              │    │
│  • DeepMind               │    │
│  • HuggingFace            │    │
└───────────────────────────┘    │
                                 │
                    Daily Updates @ 8:00 AM
```

## Module Architecture

### 1. Server Module (`server.py`)

**Responsibility**: MCP protocol implementation and request routing

**Key Components**:
- `AITechCompanionServer`: Main server class
- Tool registration and handler mapping
- JSON-RPC communication via stdio
- Error handling and response formatting

**Tool Handlers**:
- Each MCP tool has a dedicated async handler method
- Handlers coordinate between modules (news, tools, db, scheduler)
- Return formatted `TextContent` responses

**Flow**:
```
Client Request → JSON-RPC Parser → Tool Router → Handler Method →
Response Formatter → JSON-RPC Response → Client
```

### 2. News Module (`news.py`)

**Responsibility**: News aggregation, extraction, and summarization

**Key Classes**:

#### `NewsSource`
- Configuration object for news sources
- Properties: name, url, category

#### `NewsAggregator`
- Fetches HTML content from news sources
- Extracts article data using BeautifulSoup4
- Generates summaries (short, full, top 5)
- Extracts keywords and trending topics

**Web Scraping Pipeline**:
```
Source URL → HTTP Fetch → HTML Parse → Article Extraction →
Keyword Extraction → Summary Generation → Storage
```

**Extraction Logic**:
- Generic selectors for cross-site compatibility
- Multiple fallback strategies for robustness
- Handles various article structures

#### `NewsSummarizer`
- Categorizes news articles
- Creates comprehensive news packages
- Formats summaries in markdown

### 3. Tool Recommender Module (`tool_recommender.py`)

**Responsibility**: AI tool discovery and recommendation

**Key Classes**:

#### `TaskAnalyzer`
- Natural language processing of task descriptions
- Keyword-based category detection
- Multi-category scoring algorithm

**Category Detection Algorithm**:
```python
for each category:
    score = count(keywords_in_task)
primary_category = highest_scored_category
```

#### `AIToolRecommender`
- Manages tool database
- Performs semantic matching
- Ranks tools by capability score
- Formats recommendations

**Tool Database Structure**:
```python
{
    'category': [
        {
            'name': str,
            'description': str,
            'url': str,
            'pricing': str,
            'capability_score': int,
            'features': [str],
            'pros': [str],
            'cons': [str]
        }
    ]
}
```

**Recommendation Flow**:
```
Task Description → Analysis → Category Detection → Database Query →
Score Ranking → Alternative Selection → Formatting → Response
```

### 4. Scheduler Module (`scheduler.py`)

**Responsibility**: Automated task scheduling and execution

**Key Components**:

#### `NewsScheduler`
- Uses APScheduler for background tasks
- Manages cron-style job scheduling
- Handles job lifecycle (start, stop, status)

**Scheduled Jobs**:
1. **Daily News Update**: Runs at configured time (default 8:00 AM)
   - Fetches fresh news
   - Saves to database
   - Logs results

2. **Daily Cleanup**: Runs at midnight
   - Removes articles older than 14 days
   - Maintains database size

**Scheduler States**:
```
Stopped → Start() → Running → Stop() → Stopped
                    ↓
                Next Run Time
```

### 5. Database Module (`db.py`)

**Responsibility**: Data persistence and retrieval

**Database Schema**:

#### `news_articles`
```sql
CREATE TABLE news_articles (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    summary TEXT,
    full_text TEXT,
    url TEXT,
    source TEXT,
    category TEXT,
    keywords TEXT,  -- JSON array
    created_at TIMESTAMP,
    updated_at TIMESTAMP
)
```

#### `news_categories`
```sql
CREATE TABLE news_categories (
    id INTEGER PRIMARY KEY,
    name TEXT UNIQUE NOT NULL,
    description TEXT
)
```

#### `tool_queries`
```sql
CREATE TABLE tool_queries (
    id INTEGER PRIMARY KEY,
    query TEXT NOT NULL,
    results TEXT,  -- JSON array
    created_at TIMESTAMP
)
```

#### `ai_tools`
```sql
CREATE TABLE ai_tools (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    url TEXT,
    category TEXT,
    pricing TEXT,
    capability_score INTEGER,
    features TEXT,  -- JSON array
    pros TEXT,      -- JSON array
    cons TEXT,      -- JSON array
    created_at TIMESTAMP,
    updated_at TIMESTAMP
)
```

**Database Operations**:
- CRUD for news articles
- Query by date, category, keywords
- Automatic cleanup of old data
- Query history tracking

### 6. Utilities Module (`utils.py`)

**Responsibility**: Shared helper functions

**Key Functions**:
- `format_timestamp()`: Timestamp formatting
- `sanitize_text()`: Text cleaning and truncation
- `parse_keywords()`: Keyword parsing from various formats
- `create_error_response()`: Standardized error responses
- `create_success_response()`: Standardized success responses
- `format_article_for_display()`: Article formatting
- `format_tool_for_display()`: Tool formatting

## Data Flow Diagrams

### News Aggregation Flow

```
┌──────────┐
│  Trigger │ (Manual or Scheduled)
└────┬─────┘
     │
     ▼
┌────────────────┐
│ NewsAggregator │
└────┬───────────┘
     │
     ▼
┌──────────────────┐
│ Fetch All Sources│ (Parallel HTTP requests)
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│  Parse HTML      │ (BeautifulSoup4)
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Extract Articles │ (Generic selectors)
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Extract Keywords │ (NLP processing)
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│  Save to DB      │ (SQLite transaction)
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Generate Summary │ (Categorized, formatted)
└──────────────────┘
```

### Tool Recommendation Flow

```
┌──────────────────┐
│ User Task Query  │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│  Task Analyzer   │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Keyword Matching │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│Category Detection│
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│  Database Query  │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│  Score & Rank    │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│Select Alternatives│
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Format Response  │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│  Save to History │
└──────────────────┘
```

## MCP Protocol Implementation

### Communication Flow

```
Client                          Server
  │                              │
  ├──── JSON-RPC Request ──────→ │
  │     (via stdio)              │
  │                              ├── Parse Request
  │                              ├── Validate Tool
  │                              ├── Execute Handler
  │                              ├── Format Response
  │ ←──── JSON-RPC Response ───┤
  │     (via stdio)              │
```

### Tool Schema Example

```json
{
  "name": "get_daily_news",
  "description": "Get today's AI and tech news",
  "inputSchema": {
    "type": "object",
    "properties": {
      "format": {
        "type": "string",
        "enum": ["short", "full", "top5", "all"]
      },
      "category": {
        "type": "string"
      }
    }
  }
}
```

### Response Format

```json
{
  "type": "text",
  "text": "Formatted markdown content..."
}
```

## Scalability Considerations

### Current Scale
- **News Sources**: 7 (can scale to 20+)
- **Tool Database**: 15+ tools (can scale to 100+)
- **Database Size**: ~50MB for 14 days (scales linearly)
- **Request Throughput**: Designed for single-user local use

### Scaling Strategies

**Horizontal Scaling** (if needed):
- Add more news sources to configuration
- Expand tool database categories
- Implement distributed scraping

**Vertical Scaling**:
- Increase database retention period
- Add more detailed article content
- Cache frequently accessed queries

**Performance Optimizations**:
- Parallel news fetching (already implemented)
- Database indexing on commonly queried fields
- Response caching for repeated queries

## Error Handling Strategy

### Levels of Error Handling

1. **HTTP Request Level**
   - Timeout handling (10s default)
   - Retry logic not implemented (single attempt)
   - Fallback to other sources on failure

2. **Parsing Level**
   - Multiple selector fallbacks
   - Graceful degradation on parsing errors
   - Logging of failed extractions

3. **Database Level**
   - Transaction rollback on errors
   - Constraint violation handling
   - Connection pooling for reliability

4. **MCP Tool Level**
   - Standardized error responses
   - Detailed error messages
   - Exception logging

### Error Response Format

```python
{
    'error': 'Error description',
    'details': 'Additional context',
    'timestamp': 'ISO-8601 timestamp'
}
```

## Security Considerations

### Current Security Features
- **Local-only operation**: No external API calls
- **No authentication**: Assumes trusted local environment
- **SQL injection prevention**: Parameterized queries
- **Input validation**: Schema-based validation via MCP

### Threat Model
- **Threat**: Malicious news source content
  - **Mitigation**: HTML sanitization, text truncation

- **Threat**: Database corruption
  - **Mitigation**: Transaction integrity, regular cleanup

- **Threat**: Excessive resource usage
  - **Mitigation**: Request timeouts, limited scraping

## Testing Strategy

### Test Coverage

**Unit Tests** (25 tests):
- `test_news.py`: NewsAggregator, NewsSummarizer
- `test_tools.py`: TaskAnalyzer, AIToolRecommender
- `test_server.py`: MCP server handlers

**Test Categories**:
1. **Module Tests**: Individual class testing
2. **Integration Tests**: Module interaction testing
3. **Handler Tests**: MCP tool handler testing

**Coverage Areas**:
- ✅ Data extraction
- ✅ Categorization logic
- ✅ Recommendation algorithm
- ✅ Database operations
- ✅ Response formatting
- ✅ Error handling

## Deployment

### Local Deployment
```bash
./run.sh
```

### Virtual Environment
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m mcp_server.server
```

### MCP Client Integration
Add to MCP client configuration:
```json
{
  "mcpServers": {
    "ai-tech-companion": {
      "command": "python",
      "args": ["-m", "mcp_server.server"],
      "cwd": "/path/to/project"
    }
  }
}
```

## Monitoring & Logging

### Logging Strategy
- **Level**: INFO for normal operations, ERROR for failures
- **Format**: Python logging module with timestamps
- **Output**: stdout/stderr (captured by MCP client)

### Logged Events
- Server startup/shutdown
- News fetch operations
- Database operations
- Tool recommendations
- Errors and exceptions

## Future Architecture Improvements

### Planned Enhancements
1. **Caching Layer**: Redis for frequently accessed data
2. **Async Web Scraping**: aiohttp for faster parallel fetching
3. **Web UI**: FastAPI-based dashboard
4. **Plugin System**: User-defined news sources and tools
5. **Advanced NLP**: Better task understanding using embeddings
6. **Multi-user Support**: User accounts and preferences

### Refactoring Opportunities
- Extract news source configurations to JSON
- Implement factory pattern for tool database
- Add dependency injection for better testability
- Create abstract base classes for extensibility

---

**Document Version**: 1.0
**Last Updated**: 2025-11-14
**Author**: AI Tech Daily Companion Team
