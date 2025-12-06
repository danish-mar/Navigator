from datetime import datetime
from pathlib import Path
from typing import List, Dict

from core.config import config
from core.database import Database
from api.lastfm import LastFMClient
from utils.downloader import YouTubeDownloader

class ManualDownloader:
    def __init__(self, db: Database):
        self.db = db
        self.lastfm = LastFMClient(config.LASTFM_API_KEY, config.LASTFM_USERNAME)
    
    def download_artist_tracks(self, artist_name: str, num_tracks: int = 10):
        """Download top tracks from an artist"""
        print(f"\n🎵 Downloading tracks from: {artist_name}")
        print("="*60 + "\n")
        
        # Create manual download folder
        manual_folder = f"Manual-{datetime.now().strftime('%Y-%m-%d')}"
        download_dir = config.DISCOVERY_DIR / manual_folder
        download_dir.mkdir(parents=True, exist_ok=True)
        
        # Get artist's top tracks
        print(f"📊 Fetching top {num_tracks} tracks from Last.fm...")
        tracks = self.lastfm.get_artist_top_tracks(artist_name, limit=num_tracks)
        
        if not tracks:
            print(f"❌ No tracks found for artist: {artist_name}")
            return
        
        print(f"✅ Found {len(tracks)} tracks\n")
        
        # Download tracks
        downloader = YouTubeDownloader(download_dir)
        downloaded_count = 0
        
        for i, track in enumerate(tracks, 1):
            print(f"[{i}/{len(tracks)}] {track['name']}")
            
            result = downloader.download_track(track['name'], track['artist'])
            
            if result:
                # Save to database
                track_data = {
                    'track_name': track['name'],
                    'artist_name': track['artist'],
                    'youtube_url': result['youtube_url'],
                    'file_path': result['file_path'],
                    'week_folder': manual_folder,
                    'status': 'manual'  # Mark as manual download
                }
                
                self.db.add_track(track_data)
                downloaded_count += 1
                print(f"   ✅ Downloaded\n")
            else:
                print(f"   ❌ Failed\n")
        
        print("="*60)
        print(f"✨ Downloaded {downloaded_count}/{len(tracks)} tracks")
        print(f"📁 Location: {download_dir}")
        print("="*60 + "\n")
    
    def download_specific_track(self, track_name: str, artist_name: str):
        """Download a specific track"""
        print(f"\n🎵 Downloading: {track_name} - {artist_name}")
        print("="*60 + "\n")
        
        # Create manual download folder
        manual_folder = f"Manual-{datetime.now().strftime('%Y-%m-%d')}"
        download_dir = config.DISCOVERY_DIR / manual_folder
        download_dir.mkdir(parents=True, exist_ok=True)
        
        # Download
        downloader = YouTubeDownloader(download_dir)
        result = downloader.download_track(track_name, artist_name)
        
        if result:
            # Save to database
            track_data = {
                'track_name': track_name,
                'artist_name': artist_name,
                'youtube_url': result['youtube_url'],
                'file_path': result['file_path'],
                'week_folder': manual_folder,
                'status': 'manual'
            }
            
            self.db.add_track(track_data)
            
            print("✅ Download successful!")
            print(f"📁 Location: {result['file_path']}")
        else:
            print("❌ Download failed")
        
        print("="*60 + "\n")
    
    def interactive_artist_search(self):
        """Interactive artist search and download"""
        print("\n🔍 Artist Search & Download")
        print("="*60 + "\n")
        
        artist_query = input("Enter artist name to search: ").strip()
        
        if not artist_query:
            print("❌ No artist entered")
            return
        
        # Search for artists
        print(f"\n🔍 Searching for '{artist_query}'...")
        artists = self.lastfm.search_artist(artist_query, limit=5)
        
        if not artists:
            print("❌ No artists found")
            return
        
        print("\nResults:")
        for i, artist in enumerate(artists, 1):
            print(f"  {i}. {artist['name']} ({artist['listeners']:,} listeners)")
        
        # Select artist
        try:
            choice = int(input("\nSelect artist (number): "))
            if 1 <= choice <= len(artists):
                selected = artists[choice - 1]
                
                num_tracks = int(input(f"How many tracks to download? (max 50): "))
                num_tracks = min(max(1, num_tracks), 50)
                
                self.download_artist_tracks(selected['name'], num_tracks)
            else:
                print("❌ Invalid selection")
        except ValueError:
            print("❌ Invalid input")
    
    def interactive_track_search(self):
        """Interactive track search and download"""
        print("\n🔍 Track Search & Download")
        print("="*60 + "\n")
        
        track_query = input("Enter track name to search: ").strip()
        
        if not track_query:
            print("❌ No track entered")
            return
        
        # Search for tracks
        print(f"\n🔍 Searching for '{track_query}'...")
        tracks = self.lastfm.search_track(track_query, limit=10)
        
        if not tracks:
            print("❌ No tracks found")
            return
        
        print("\nResults:")
        for i, track in enumerate(tracks, 1):
            print(f"  {i}. {track['name']} - {track['artist']}")
        
        # Select tracks (multiple selection)
        try:
            choices = input("\nSelect tracks (comma-separated numbers, e.g., 1,3,5): ").strip()
            selected_indices = [int(x.strip()) - 1 for x in choices.split(',')]
            
            for idx in selected_indices:
                if 0 <= idx < len(tracks):
                    track = tracks[idx]
                    self.download_specific_track(track['name'], track['artist'])
                    
        except (ValueError, IndexError):
            print("❌ Invalid selection")

# Test function
def test_manual_download():
    from core.config import config
    from core.database import Database
    
    db = Database(config.DB_PATH)
    downloader = ManualDownloader(db)
    
    # Test menu
    while True:
        print("\n" + "="*60)
        print("NAVIGATOR - Manual Download")
        print("="*60)
        print("\n1. Search and download artist")
        print("2. Search and download track")
        print("3. Download specific track (direct)")
        print("4. Exit")
        
        choice = input("\nSelect option: ").strip()
        
        if choice == '1':
            downloader.interactive_artist_search()
        elif choice == '2':
            downloader.interactive_track_search()
        elif choice == '3':
            artist = input("Artist name: ").strip()
            track = input("Track name: ").strip()
            if artist and track:
                downloader.download_specific_track(track, artist)
        elif choice == '4':
            break

if __name__ == "__main__":
    test_manual_download()
