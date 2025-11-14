"""
Database module for AI Tech Daily Companion MCP Server.
Handles all data persistence using SQLite.
"""

import sqlite3
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Database:
    """Manages SQLite database operations for news and tool queries."""

    def __init__(self, db_path: str = "data/companion.db"):
        """Initialize database connection and create tables if they don't exist."""
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()

    def _create_tables(self):
        """Create all necessary tables."""
        cursor = self.conn.cursor()

        # News articles table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS news_articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                summary TEXT,
                full_text TEXT,
                url TEXT,
                source TEXT,
                category TEXT,
                keywords TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # News categories table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS news_categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                description TEXT
            )
        """)

        # Tool queries table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tool_queries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query TEXT NOT NULL,
                results TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # AI tools table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ai_tools (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                url TEXT,
                category TEXT,
                pricing TEXT,
                capability_score INTEGER,
                features TEXT,
                pros TEXT,
                cons TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Insert default categories
        categories = [
            ("AI Research", "Latest research papers, breakthroughs, and academic publications"),
            ("AI Product Launches", "New AI products, services, and platform releases"),
            ("Developer Tools", "Development tools, frameworks, libraries, and APIs"),
            ("Hardware", "AI chips, GPUs, and hardware innovations"),
            ("Tech Regulation", "AI policy, regulations, ethics, and governance")
        ]

        for name, desc in categories:
            cursor.execute(
                "INSERT OR IGNORE INTO news_categories (name, description) VALUES (?, ?)",
                (name, desc)
            )

        self.conn.commit()
        logger.info("Database tables created successfully")

    def save_news_article(self, article: Dict[str, Any]) -> int:
        """Save a news article to the database."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO news_articles
            (title, summary, full_text, url, source, category, keywords)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            article.get('title'),
            article.get('summary'),
            article.get('full_text'),
            article.get('url'),
            article.get('source'),
            article.get('category'),
            json.dumps(article.get('keywords', []))
        ))
        self.conn.commit()
        return cursor.lastrowid

    def get_recent_news(self, days: int = 14, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get news articles from the last N days."""
        cursor = self.conn.cursor()
        cutoff_date = datetime.now() - timedelta(days=days)

        if category:
            cursor.execute("""
                SELECT * FROM news_articles
                WHERE created_at >= ? AND category = ?
                ORDER BY created_at DESC
            """, (cutoff_date, category))
        else:
            cursor.execute("""
                SELECT * FROM news_articles
                WHERE created_at >= ?
                ORDER BY created_at DESC
            """, (cutoff_date,))

        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    def get_today_news(self) -> List[Dict[str, Any]]:
        """Get today's news articles."""
        cursor = self.conn.cursor()
        today = datetime.now().date()
        cursor.execute("""
            SELECT * FROM news_articles
            WHERE DATE(created_at) = ?
            ORDER BY created_at DESC
        """, (today,))

        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    def get_news_by_category(self, category: str, days: int = 7) -> List[Dict[str, Any]]:
        """Get news articles by category."""
        return self.get_recent_news(days=days, category=category)

    def get_all_categories(self) -> List[Dict[str, str]]:
        """Get all news categories."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM news_categories")
        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    def cleanup_old_news(self, days: int = 14):
        """Remove news articles older than N days."""
        cursor = self.conn.cursor()
        cutoff_date = datetime.now() - timedelta(days=days)
        cursor.execute("""
            DELETE FROM news_articles
            WHERE created_at < ?
        """, (cutoff_date,))
        self.conn.commit()
        logger.info(f"Cleaned up news older than {days} days")

    def save_tool_query(self, query: str, results: List[Dict[str, Any]]) -> int:
        """Save a tool recommendation query."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO tool_queries (query, results)
            VALUES (?, ?)
        """, (query, json.dumps(results)))
        self.conn.commit()
        return cursor.lastrowid

    def get_previous_queries(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Get previous tool queries."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT id, query, created_at
            FROM tool_queries
            ORDER BY created_at DESC
            LIMIT ?
        """, (limit,))

        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    def save_ai_tool(self, tool: Dict[str, Any]) -> int:
        """Save an AI tool to the database."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO ai_tools
            (name, description, url, category, pricing, capability_score, features, pros, cons)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            tool.get('name'),
            tool.get('description'),
            tool.get('url'),
            tool.get('category'),
            tool.get('pricing'),
            tool.get('capability_score'),
            json.dumps(tool.get('features', [])),
            json.dumps(tool.get('pros', [])),
            json.dumps(tool.get('cons', []))
        ))
        self.conn.commit()
        return cursor.lastrowid

    def search_tools(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """Search for AI tools by category."""
        cursor = self.conn.cursor()

        if category:
            cursor.execute("""
                SELECT * FROM ai_tools
                WHERE category = ?
                ORDER BY capability_score DESC
            """, (category,))
        else:
            cursor.execute("""
                SELECT * FROM ai_tools
                ORDER BY capability_score DESC
            """)

        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    def close(self):
        """Close database connection."""
        self.conn.close()
        logger.info("Database connection closed")


# Global database instance
_db_instance = None

def get_db() -> Database:
    """Get or create global database instance."""
    global _db_instance
    if _db_instance is None:
        _db_instance = Database()
    return _db_instance
