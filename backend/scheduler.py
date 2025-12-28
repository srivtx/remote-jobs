"""
Scheduler Service
=================
This service runs the job fetcher automatically on a schedule.

WHY USE A SCHEDULER?
- Jobs are posted throughout the day on various sites
- Manually triggering fetches is tedious
- Automated fetching ensures we always have fresh data
- Running twice daily catches morning and afternoon postings

HOW APSCHEDULER WORKS:
- APScheduler is like a cron job but runs inside Python
- We can schedule functions to run at specific times
- It runs in the background while FastAPI serves requests
"""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create a background scheduler instance
# This runs jobs in a separate thread, not blocking the main app
scheduler = BackgroundScheduler()


def scheduled_fetch_job():
    """
    This function is called by the scheduler.
    It creates a new database session and fetches all jobs.
    
    Note: We import inside the function to avoid circular imports
    and ensure a fresh database session for each run.
    """
    logger.info("⏰ Scheduled job fetch starting...")
    
    try:
        # Import here to avoid circular imports
        from database import SessionLocal
        from services.rss_fetcher import fetch_all_rss_jobs
        
        # Create a new database session
        db = SessionLocal()
        
        try:
            result = fetch_all_rss_jobs(db)
            logger.info(f"✅ Scheduled fetch complete: {result['new_jobs_count']} new jobs")
        finally:
            db.close()
            
    except Exception as e:
        logger.error(f"❌ Scheduled fetch failed: {str(e)}")


def start_scheduler():
    """
    Start the background scheduler.
    Call this when the FastAPI app starts.
    """
    if scheduler.running:
        logger.info("Scheduler is already running")
        return
    
    # Schedule job to run twice daily: 8 AM and 6 PM
    # 
    # CronTrigger parameters:
    #   hour='8,18' - Run at 8:00 and 18:00 (6 PM)
    #   minute='0'  - At the start of the hour
    #
    # You can customize this! Examples:
    #   hour='*/6' - Every 6 hours
    #   hour='9', minute='30' - Once daily at 9:30 AM
    
    scheduler.add_job(
        scheduled_fetch_job,
        trigger=CronTrigger(hour='8,18', minute='0'),
        id='fetch_jobs',
        name='Fetch remote jobs from all sources',
        replace_existing=True,  # Replace if job with same ID exists
    )
    
    # Start the scheduler
    scheduler.start()
    logger.info("🚀 Scheduler started! Jobs will be fetched at 8 AM and 6 PM daily.")


def stop_scheduler():
    """
    Stop the scheduler gracefully.
    Call this when the FastAPI app shuts down.
    """
    if scheduler.running:
        scheduler.shutdown()
        logger.info("Scheduler stopped.")


def trigger_manual_fetch():
    """
    Manually trigger a job fetch outside of the schedule.
    Useful for the /jobs/fetch API endpoint.
    """
    scheduled_fetch_job()
