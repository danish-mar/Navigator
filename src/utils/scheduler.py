from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime

from core.config import config
from core.database import Database
from core.discovery import DiscoveryEngine
from core.cleanup import CleanupEngine
from api.navidrome import NavidromeClient

class NavigatorScheduler:
    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self.db = Database(config.DB_PATH)
        self.navidrome = NavidromeClient(
            config.NAVIDROME_URL,
            config.NAVIDROME_USERNAME,
            config.NAVIDROME_PASSWORD
        )
    
    def discovery_job(self):
        """Weekly discovery job"""
        print(f"\n⏰ Scheduled discovery job triggered at {datetime.now()}")
        
        try:
            engine = DiscoveryEngine(self.db)
            engine.run_weekly_discovery()
        except Exception as e:
            print(f"❌ Discovery job failed: {e}")
    
    def cleanup_job(self):
        """Weekly cleanup job"""
        print(f"\n⏰ Scheduled cleanup job triggered at {datetime.now()}")
        
        try:
            # Get last week's folder
            from datetime import timedelta
            last_week = datetime.now() - timedelta(days=7)
            week_folder = f"Week-{last_week.strftime('%Y-%m-%d')}"
            
            engine = CleanupEngine(self.db, self.navidrome)
            engine.run_cleanup(week_folder)
        except Exception as e:
            print(f"❌ Cleanup job failed: {e}")
    
    def start(self):
        """Start scheduler"""
        # Weekly discovery - Every Sunday at 9 AM
        self.scheduler.add_job(
            self.discovery_job,
            'cron',
            day_of_week='sun',
            hour=9,
            minute=0,
            id='weekly_discovery'
        )
        
        # Weekly cleanup - Every Saturday at 11 PM
        self.scheduler.add_job(
            self.cleanup_job,
            'cron',
            day_of_week='sat',
            hour=23,
            minute=0,
            id='weekly_cleanup'
        )
        
        self.scheduler.start()
        print("✅ Scheduler started")
        print("   📅 Discovery: Every Sunday at 9:00 AM")
        print("   🧹 Cleanup: Every Saturday at 11:00 PM")
    
    def stop(self):
        """Stop scheduler"""
        self.scheduler.shutdown()
        self.db.close()
