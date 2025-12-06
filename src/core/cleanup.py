import shutil
from pathlib import Path
from typing import List
from datetime import datetime, timedelta

from core.config import config
from core.database import Database
from core.models import DiscoveredTrack
from api.navidrome import NavidromeClient

class CleanupEngine:
    def __init__(self, db: Database, navidrome: NavidromeClient):
        self.db = db
        self.navidrome = navidrome
    
    def run_cleanup(self, week_folder: str):
        """Clean up tracks from a week based on engagement"""
        print("\n" + "="*60)
        print("🧹 NAVIGATOR - Smart Cleanup Starting")
        print("="*60 + "\n")
        
        print(f"📁 Analyzing folder: {week_folder}")
        
        # Get pending tracks for this week
        tracks = self.db.get_pending_tracks(week_folder)
        
        if not tracks:
            print("❌ No pending tracks found for this week")
            return
        
        print(f"📊 Found {len(tracks)} tracks to analyze\n")
        
        # Sync play counts from Navidrome
        print("🔄 Syncing play counts from Navidrome...")
        self._sync_play_counts(tracks)
        
        # Analyze and decide
        kept_tracks = []
        deleted_tracks = []
        
        for track in tracks:
            should_keep = self._should_keep_track(track)
            
            if should_keep:
                kept_tracks.append(track)
            else:
                deleted_tracks.append(track)
        
        # Process keepers
        print(f"\n✅ Keeping {len(kept_tracks)} tracks:")
        for track in kept_tracks:
            self._keep_track(track)
        
        # Process deletions
        print(f"\n🗑️  Deleting {len(deleted_tracks)} tracks:")
        for track in deleted_tracks:
            self._delete_track(track)
        
        # Summary
        print("\n" + "="*60)
        print("✨ CLEANUP COMPLETE!")
        print("="*60)
        print(f"✅ Kept: {len(kept_tracks)}")
        print(f"🗑️  Deleted: {len(deleted_tracks)}")
        print(f"📈 Keep rate: {len(kept_tracks)/len(tracks)*100:.1f}%")
        print("="*60 + "\n")
    
    def _sync_play_counts(self, tracks: List[DiscoveredTrack]):
        """Update play counts from Navidrome"""
        for track in tracks:
            if not track.file_path:
                continue
            
            # Find song in Navidrome
            song = self.navidrome.get_song_by_path(track.file_path)
            
            if song:
                play_count = self.navidrome.get_play_count(song['id'])
                favorited = self.navidrome.is_favorited(song['id'])
                
                # Update in database
                with self.db.get_session() as session:
                    db_track = session.get(DiscoveredTrack, track.id)
                    if db_track:
                        db_track.play_count = play_count
                        db_track.favorited = favorited
                        db_track.navidrome_song_id = song['id']
                        session.commit()
                
                print(f"   {track.track_name}: {play_count} plays, {'⭐' if favorited else '  '}")
    
    def _should_keep_track(self, track: DiscoveredTrack) -> bool:
        """Decide if track should be kept"""
        # Keep if favorited
        if track.favorited:
            return True
        
        # Keep if played enough times
        if track.play_count >= config.KEEP_THRESHOLD:
            return True
        
        return False
    
    def _keep_track(self, track: DiscoveredTrack):
        """Move track to Rough folder"""
        if not track.file_path or not Path(track.file_path).exists():
            return
        
        source = Path(track.file_path)
        config.ROUGH_DIR.mkdir(parents=True, exist_ok=True)
        destination = config.ROUGH_DIR / source.name
        
        try:
            shutil.move(str(source), str(destination))
            
            # Update database
            with self.db.get_session() as session:
                db_track = session.get(DiscoveredTrack, track.id)
                if db_track:
                    db_track.status = "kept"
                    db_track.kept_date = datetime.now()
                    db_track.file_path = str(destination)
                    session.commit()
            
            reason = "⭐ favorited" if track.favorited else f"🎧 {track.play_count} plays"
            print(f"   ✅ {track.track_name} ({reason})")
        
        except Exception as e:
            print(f"   ❌ Failed to move {track.track_name}: {e}")
    
    def _delete_track(self, track: DiscoveredTrack):
        """Delete track file"""
        if not track.file_path or not Path(track.file_path).exists():
            return
        
        try:
            Path(track.file_path).unlink()
            
            # Update database
            with self.db.get_session() as session:
                db_track = session.get(DiscoveredTrack, track.id)
                if db_track:
                    db_track.status = "deleted"
                    db_track.deleted_date = datetime.now()
                    session.commit()
            
            print(f"   🗑️  {track.track_name} ({track.play_count} plays)")
        
        except Exception as e:
            print(f"   ❌ Failed to delete {track.track_name}: {e}")

# Test function
def test_cleanup():
    from src.core.config import config
    from src.core.database import Database
    from src.api.navidrome import NavidromeClient
    
    db = Database(config.DB_PATH)
    navidrome = NavidromeClient(
        config.NAVIDROME_URL,
        config.NAVIDROME_USERNAME,
        config.NAVIDROME_PASSWORD
    )
    
    engine = CleanupEngine(db, navidrome)
    
    # Test with most recent week folder
    week_folder = input("Enter week folder to cleanup (e.g., Week-2025-12-01): ")
    engine.run_cleanup(week_folder)

if __name__ == "__main__":
    test_cleanup()
