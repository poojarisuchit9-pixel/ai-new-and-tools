"""
Scheduler module for automated news updates.
Runs daily news updates at scheduled times.
"""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
import logging
from typing import Callable, Optional

from .news import NewsAggregator, NewsSummarizer
from .db import get_db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NewsScheduler:
    """Manages scheduled news updates."""

    def __init__(self, update_hour: int = 8, update_minute: int = 0):
        """
        Initialize the scheduler.

        Args:
            update_hour: Hour of the day to run updates (0-23)
            update_minute: Minute of the hour to run updates (0-59)
        """
        self.scheduler = BackgroundScheduler()
        self.update_hour = update_hour
        self.update_minute = update_minute
        self.aggregator = NewsAggregator()
        self.summarizer = NewsSummarizer()
        self.db = get_db()
        self.is_running = False

    def update_news(self):
        """Fetch and store latest news."""
        try:
            logger.info("Starting scheduled news update")

            # Fetch news from all sources
            articles = self.aggregator.fetch_all_news()

            if not articles:
                logger.warning("No articles fetched during scheduled update")
                return

            # Save articles to database
            saved_count = 0
            for article in articles:
                try:
                    self.db.save_news_article(article)
                    saved_count += 1
                except Exception as e:
                    logger.error(f"Error saving article: {e}")

            logger.info(f"Saved {saved_count} articles to database")

            # Cleanup old news (keep last 14 days)
            self.db.cleanup_old_news(days=14)

            logger.info("Scheduled news update completed successfully")

        except Exception as e:
            logger.error(f"Error during scheduled news update: {e}")

    def start(self):
        """Start the scheduler."""
        if self.is_running:
            logger.warning("Scheduler is already running")
            return

        # Schedule daily update
        self.scheduler.add_job(
            self.update_news,
            trigger=CronTrigger(hour=self.update_hour, minute=self.update_minute),
            id='daily_news_update',
            name='Daily News Update',
            replace_existing=True
        )

        # Also schedule cleanup job to run daily at midnight
        self.scheduler.add_job(
            lambda: self.db.cleanup_old_news(days=14),
            trigger=CronTrigger(hour=0, minute=0),
            id='daily_cleanup',
            name='Daily Cleanup',
            replace_existing=True
        )

        self.scheduler.start()
        self.is_running = True

        logger.info(f"Scheduler started. News will update daily at {self.update_hour:02d}:{self.update_minute:02d}")

    def stop(self):
        """Stop the scheduler."""
        if not self.is_running:
            logger.warning("Scheduler is not running")
            return

        self.scheduler.shutdown()
        self.is_running = False
        logger.info("Scheduler stopped")

    def trigger_immediate_update(self):
        """Trigger an immediate news update (outside of schedule)."""
        logger.info("Triggering immediate news update")
        self.update_news()

    def get_next_run_time(self) -> Optional[datetime]:
        """Get the next scheduled run time."""
        job = self.scheduler.get_job('daily_news_update')
        if job:
            return job.next_run_time
        return None

    def get_status(self) -> dict:
        """Get scheduler status."""
        return {
            'is_running': self.is_running,
            'update_time': f"{self.update_hour:02d}:{self.update_minute:02d}",
            'next_run': self.get_next_run_time().isoformat() if self.get_next_run_time() else None,
            'jobs': [
                {
                    'id': job.id,
                    'name': job.name,
                    'next_run': job.next_run_time.isoformat() if job.next_run_time else None
                }
                for job in self.scheduler.get_jobs()
            ]
        }


# Global scheduler instance
_scheduler_instance = None


def get_scheduler(update_hour: int = 8, update_minute: int = 0) -> NewsScheduler:
    """Get or create global scheduler instance."""
    global _scheduler_instance
    if _scheduler_instance is None:
        _scheduler_instance = NewsScheduler(update_hour, update_minute)
    return _scheduler_instance


def start_scheduler(update_hour: int = 8, update_minute: int = 0):
    """Start the global scheduler."""
    scheduler = get_scheduler(update_hour, update_minute)
    scheduler.start()
    return scheduler
