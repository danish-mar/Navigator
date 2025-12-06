from typing import List, Dict
from datetime import datetime
from pathlib import Path

from core.config import config
from core.database import Database
from core.models import DiscoveredTrack
from api.navidrome import NavidromeClient

class NavidromeSync:
    def __init__(self, db: Database, navidrome: NavidromeClient):
        self.db = db
        self.navidrome = navidrome
    
    def sync_play_counts(self, track_ids: List[int] = None):
        """Sync play counts from Navidrome to Navigator database"""
        print("\n🔄 Syncing play counts from Navidrome...")
        print("="*60 + "\n")
        
        # Get tracks to sync
        if track_ids:
            tracks = [self.db.get_track_by_id(tid) for tid in track_ids]
            tracks = [t for t in tracks if t]
        else:
            with self.db.get_session() as session:
                from sqlalchemy import select, or_
                stmt = select(DiscoveredTrack).where(
                    or_(
                        DiscoveredTrack.status == "pending",
                        DiscoveredTrack.status == "kept",
                        DiscoveredTrack.status == "manual"
                    )
                )
                tracks = list(session.scalars(stmt).all())
        
        if not tracks:
            print("❌ No tracks to sync")
            return
        
        print(f"📊 Syncing {len(tracks)} tracks...\n")
        
        synced_count = 0
        updated_count = 0
        
        for track in tracks:
            if not track.file_path:
                continue
            
            song = self.navidrome.get_song_by_path(track.file_path)
            
            if song:
                old_plays = track.play_count
                new_plays = self.navidrome.get_play_count(song['id'])
                favorited = self.navidrome.is_favorited(song['id'])
                
                with self.db.get_session() as session:
                    db_track = session.get(DiscoveredTrack, track.id)
                    if db_track:
                        db_track.play_count = new_plays
                        db_track.favorited = favorited
                        db_track.navidrome_song_id = song['id']
                        
                        if new_plays > 0:
                            db_track.last_played = datetime.now()
                        
                        session.commit()
                
                if old_plays != new_plays:
                    updated_count += 1
                    fav = '⭐' if favorited else '  '
                    print(f"   {fav} {track.track_name} - {track.artist_name}")
                    print(f"      {old_plays} → {new_plays} plays (+{new_plays - old_plays})")
                
                synced_count += 1
        
        print(f"\n✅ Synced {synced_count}/{len(tracks)} tracks")
        print(f"📈 {updated_count} tracks had play count changes")
        print("="*60 + "\n")
    
    def import_entire_library(self, dry_run: bool = False):
        """Import ALL music from Navidrome library into Navigator"""
        print("\n📥 Importing Entire Navidrome Library")
        print("="*60 + "\n")
        
        # Get all artists
        print("🔍 Fetching all artists from Navidrome...")
        artists = self.navidrome.get_all_artists()
        
        if not artists:
            print("❌ No artists found in Navidrome")
            return
        
        print(f"✅ Found {len(artists)} artists\n")
        
        if not dry_run:
            confirm = input(f"⚠️  This will import ALL tracks from Navidrome. Continue? (yes/no): ")
            if confirm.lower() != 'yes':
                print("❌ Cancelled")
                return
        
        print("\n📊 Importing tracks...\n")
        
        imported_count = 0
        skipped_count = 0
        total_tracks = 0
        
        for i, artist in enumerate(artists, 1):
            artist_name = artist.get('name', 'Unknown')
            artist_id = artist.get('id')
            
            print(f"[{i}/{len(artists)}] 🎤 {artist_name}")
            
            # Get artist's albums
            try:
                result = self.navidrome._request('getArtist', id=artist_id)
                albums = result.get('artist', {}).get('album', [])
                
                for album in albums:
                    album_id = album.get('id')
                    
                    # Get album tracks
                    album_result = self.navidrome._request('getAlbum', id=album_id)
                    songs = album_result.get('album', {}).get('song', [])
                    
                    for song in songs:
                        total_tracks += 1
                        
                        track_name = song.get('title', 'Unknown')
                        song_artist = song.get('artist', artist_name)
                        
                        # Check if already exists
                        with self.db.get_session() as session:
                            from sqlalchemy import select, and_
                            stmt = select(DiscoveredTrack).where(
                                and_(
                                    DiscoveredTrack.track_name == track_name,
                                    DiscoveredTrack.artist_name == song_artist
                                )
                            )
                            existing = session.scalar(stmt)
                        
                        if existing:
                            skipped_count += 1
                            continue
                        
                        if dry_run:
                            imported_count += 1
                            continue
                        
                        # Import track
                        track_data = {
                            'track_name': track_name,
                            'artist_name': song_artist,
                            'file_path': song.get('path'),
                            'navidrome_song_id': song.get('id'),
                            'week_folder': 'Imported-Library',
                            'status': 'kept',
                            'play_count': song.get('playCount', 0),
                            'favorited': song.get('starred') is not None,
                            'discovered_date': datetime.now()
                        }
                        
                        self.db.add_track(track_data)
                        imported_count += 1
                
                print(f"   ✅ Processed {len(albums)} albums")
            
            except Exception as e:
                print(f"   ❌ Error: {e}")
        
        print("\n" + "="*60)
        print("📊 IMPORT SUMMARY")
        print("="*60)
        print(f"Total tracks found: {total_tracks}")
        print(f"✅ Imported: {imported_count}")
        print(f"⏭️  Skipped (existing): {skipped_count}")
        
        if dry_run:
            print(f"\n💡 This was a dry run. Run without --dry-run to actually import.")
        else:
            print(f"\n✨ Library import complete!")
        
        print("="*60 + "\n")
    
    def import_starred_tracks(self):
        """Import only starred/favorited tracks from Navidrome"""
        print("\n⭐ Importing Starred Tracks from Navidrome")
        print("="*60 + "\n")
        
        print("🔍 Fetching starred tracks...")
        songs = self.navidrome.get_starred_tracks()
        
        if not songs:
            print("❌ No starred tracks found")
            return
        
        print(f"✅ Found {len(songs)} starred tracks\n")
        
        imported_count = 0
        skipped_count = 0
        
        for song in songs:
            track_name = song.get('title', 'Unknown')
            artist_name = song.get('artist', 'Unknown')
            
            # Check if already exists
            with self.db.get_session() as session:
                from sqlalchemy import select, and_
                stmt = select(DiscoveredTrack).where(
                    and_(
                        DiscoveredTrack.track_name == track_name,
                        DiscoveredTrack.artist_name == artist_name
                    )
                )
                existing = session.scalar(stmt)
            
            if existing:
                # Update to mark as favorited
                with self.db.get_session() as session:
                    db_track = session.get(DiscoveredTrack, existing.id)
                    if db_track:
                        db_track.favorited = True
                        db_track.navidrome_song_id = song.get('id')
                        session.commit()
                skipped_count += 1
                continue
            
            # Import
            track_data = {
                'track_name': track_name,
                'artist_name': artist_name,
                'file_path': song.get('path'),
                'navidrome_song_id': song.get('id'),
                'week_folder': 'Imported-Starred',
                'status': 'kept',
                'play_count': song.get('playCount', 0),
                'favorited': True,
                'discovered_date': datetime.now()
            }
            
            self.db.add_track(track_data)
            imported_count += 1
            
            print(f"   ⭐ {track_name} - {artist_name}")
        
        print(f"\n✅ Imported {imported_count} new starred tracks")
        print(f"⏭️  Updated {skipped_count} existing tracks")
        print("="*60 + "\n")
    
    def import_playlist(self, playlist_name: str = None):
        """Import tracks from a specific Navidrome playlist"""
        print("\n📋 Import from Navidrome Playlist")
        print("="*60 + "\n")
        
        playlists = self.navidrome.get_all_playlists()
        
        if not playlists:
            print("❌ No playlists found")
            return
        
        if not playlist_name:
            print("Available playlists:\n")
            for i, pl in enumerate(playlists, 1):
                print(f"  {i}. {pl['name']} ({pl['songCount']} songs)")
            
            choice = input("\nSelect playlist (number): ").strip()
            
            try:
                choice = int(choice)
                if 1 <= choice <= len(playlists):
                    selected_playlist = playlists[choice - 1]
                else:
                    print("❌ Invalid choice")
                    return
            except ValueError:
                print("❌ Invalid input")
                return
        else:
            # Find playlist by name
            selected_playlist = None
            for pl in playlists:
                if pl['name'].lower() == playlist_name.lower():
                    selected_playlist = pl
                    break
            
            if not selected_playlist:
                print(f"❌ Playlist '{playlist_name}' not found")
                return
        
        print(f"\n📋 Importing playlist: {selected_playlist['name']}")
        
        # Get playlist tracks
        result = self.navidrome._request('getPlaylist', id=selected_playlist['id'])
        songs = result.get('playlist', {}).get('entry', [])
        
        if not songs:
            print("❌ No songs in playlist")
            return
        
        print(f"✅ Found {len(songs)} tracks\n")
        
        imported_count = 0
        skipped_count = 0
        
        for song in songs:
            track_name = song.get('title', 'Unknown')
            artist_name = song.get('artist', 'Unknown')
            
            # Check if exists
            with self.db.get_session() as session:
                from sqlalchemy import select, and_
                stmt = select(DiscoveredTrack).where(
                    and_(
                        DiscoveredTrack.track_name == track_name,
                        DiscoveredTrack.artist_name == artist_name
                    )
                )
                existing = session.scalar(stmt)
            
            if existing:
                skipped_count += 1
                continue
            
            track_data = {
                'track_name': track_name,
                'artist_name': artist_name,
                'file_path': song.get('path'),
                'navidrome_song_id': song.get('id'),
                'week_folder': f'Imported-{selected_playlist["name"]}',
                'status': 'kept',
                'play_count': song.get('playCount', 0),
                'favorited': song.get('starred') is not None,
                'discovered_date': datetime.now()
            }
            
            self.db.add_track(track_data)
            imported_count += 1
            
            print(f"   ✅ {track_name} - {artist_name}")
        
        print(f"\n✅ Imported {imported_count} new tracks")
        print(f"⏭️  Skipped {skipped_count} existing tracks")
        print("="*60 + "\n")
    
    def sync_all(self):
        """Full sync: play counts only"""
        self.sync_play_counts()

# CLI function
def test_sync():
    from core.config import config
    from core.database import Database
    from api.navidrome import NavidromeClient
    
    db = Database(config.DB_PATH)
    navidrome = NavidromeClient(
        config.NAVIDROME_URL,
        config.NAVIDROME_USERNAME,
        config.NAVIDROME_PASSWORD
    )
    
    sync = NavidromeSync(db, navidrome)
    
    while True:
        print("\n" + "="*60)
        print("NAVIDROME SYNC")
        print("="*60)
        print("\n1. Sync play counts (existing tracks)")
        print("2. Import ENTIRE Navidrome library")
        print("3. Import starred tracks only")
        print("4. Import from playlist")
        print("5. Dry run (test library import)")
        print("6. Exit")
        
        choice = input("\nSelect option: ").strip()
        
        if choice == '1':
            sync.sync_play_counts()
        elif choice == '2':
            sync.import_entire_library(dry_run=False)
        elif choice == '3':
            sync.import_starred_tracks()
        elif choice == '4':
            sync.import_playlist()
        elif choice == '5':
            sync.import_entire_library(dry_run=True)
        elif choice == '6':
            break

if __name__ == "__main__":
    test_sync()
