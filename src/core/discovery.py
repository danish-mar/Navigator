from datetime import datetime
from pathlib import Path
from typing import List, Dict

from core.config import config
from core.database import Database
from api.lastfm import LastFMClient
from utils.downloader import YouTubeDownloader



class DiscoveryEngine:
    def __init__(self, db: Database):
        self.db = db
        self.lastfm = LastFMClient(config.LASTFM_API_KEY, config.LASTFM_USERNAME)
    
    def run_weekly_discovery(self):
        """Main weekly discovery workflow"""
        print("\n" + "="*60)
        print("🎵 NAVIGATOR - Weekly Discovery Starting")
        print("="*60 + "\n")
        
        # Create week folder
        week_folder = f"Week-{datetime.now().strftime('%Y-%m-%d')}"
        download_dir = config.DISCOVERY_DIR / week_folder
        download_dir.mkdir(parents=True, exist_ok=True)
        
        print(f"📁 Download folder: {download_dir}")
        
        # Create weekly cycle in DB
        week_start = datetime.now()
        week_end = datetime.now()
        cycle = self.db.create_cycle(week_start, week_end)
        
        # Step 1: Get recommendations from Last.fm
        print("\n📊 Step 1: Fetching recommendations from Last.fm...")
        recommendations = self.lastfm.get_recommendations(
            top_tracks_limit=5,
            similar_per_track=7
        )
        
        if not recommendations:
            print("❌ No recommendations found. Make sure you have listening history!")
            return
        
        print(f"✅ Got {len(recommendations)} recommendations")
        
        # Step 2: Download tracks
        print(f"\n📥 Step 2: Downloading {len(recommendations)} tracks...")
        downloader = YouTubeDownloader(download_dir)
        
        downloaded_count = 0
        for i, rec in enumerate(recommendations, 1):
            print(f"\n[{i}/{len(recommendations)}] {rec['track_name']} - {rec['artist_name']}")
            
            # Download
            result = downloader.download_track(rec['track_name'], rec['artist_name'])
            
            if result:
                # Save to database
                track_data = {
                    'track_name': rec['track_name'],
                    'artist_name': rec['artist_name'],
                    'youtube_url': result['youtube_url'],
                    'file_path': result['file_path'],
                    'week_folder': week_folder,
                    'based_on_track': rec['based_on_track'],
                    'based_on_artist': rec['based_on_artist'],
                    'similarity_score': rec['similarity_score'],
                    'status': 'pending'
                }
                
                self.db.add_track(track_data)
                downloaded_count += 1
                print(f"   ✅ Downloaded and saved to database")
            else:
                print(f"   ❌ Failed to download")
        
        # Summary
        print("\n" + "="*60)
        print("✨ DISCOVERY COMPLETE!")
        print("="*60)
        print(f"📊 Recommendations found: {len(recommendations)}")
        print(f"📥 Successfully downloaded: {downloaded_count}")
        print(f"📁 Location: {download_dir}")
        print(f"\n🎧 Check Navidrome to start listening!")
        print("="*60 + "\n")

# Test function
def test_discovery():
    from src.core.config import config
    from src.core.database import Database
    
    db = Database(config.DB_PATH)
    engine = DiscoveryEngine(db)
    
    engine.run_weekly_discovery()

if __name__ == "__main__":
    test_discovery()
