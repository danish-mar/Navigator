#!/usr/bin/env python3
"""
Navigator - Smart Music Discovery for Navidrome
"""
import sys
import argparse
from datetime import datetime
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.config import config
from core.database import Database
from core.discovery import DiscoveryEngine
from core.cleanup import CleanupEngine
from core.manual_download import ManualDownloader
from core.sync import NavidromeSync
from api.lastfm import LastFMClient
from api.navidrome import NavidromeClient
from utils.scheduler import NavigatorScheduler


def run_discovery():
    """Manually run discovery"""
    db = Database(config.DB_PATH)
    engine = DiscoveryEngine(db)
    engine.run_weekly_discovery()

def run_cleanup(week_folder: str):
    """Manually run cleanup"""
    db = Database(config.DB_PATH)
    navidrome = NavidromeClient(
        config.NAVIDROME_URL,
        config.NAVIDROME_USERNAME,
        config.NAVIDROME_PASSWORD
    )
    engine = CleanupEngine(db, navidrome)
    engine.run_cleanup(week_folder)

def run_manual_download():
    """Run interactive manual download"""
    db = Database(config.DB_PATH)
    downloader = ManualDownloader(db)
    
    while True:
        print("\n" + "="*60)
        print("NAVIGATOR - Manual Download")
        print("="*60)
        print("\n1. Search and download artist")
        print("2. Search and download track")
        print("3. Download specific track")
        print("4. Back to main menu")
        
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

def search_database(query: str, search_online: bool = True):
    """Search database AND Last.fm for tracks/artists"""
    db = Database(config.DB_PATH)
    lastfm = LastFMClient(config.LASTFM_API_KEY, config.LASTFM_USERNAME)
    
    print(f"\n🔍 Searching for: '{query}'")
    print("="*60 + "\n")
    
    # Search local database first
    print("📚 Searching local database...")
    local_results = db.search_tracks(query)
    
    if local_results:
        print(f"\n✅ Found {len(local_results)} results in your library:\n")
        
        for i, track in enumerate(local_results, 1):
            status_emoji = {
                'pending': '⏳',
                'kept': '✅',
                'deleted': '🗑️',
                'manual': '📌'
            }.get(track.status, '❓')
            
            fav = '⭐' if track.favorited else '  '
            
            print(f"{i}. {status_emoji}{fav} {track.track_name} - {track.artist_name}")
            print(f"   Status: {track.status} | Plays: {track.play_count}")
            if track.navidrome_song_id:
                print(f"   🎵 Navidrome ID: {track.navidrome_song_id}")
            if track.file_path:
                print(f"   📁 {track.file_path}")
            print()
    else:
        print("❌ No results in local database\n")
    
    # Search Last.fm if enabled
    if search_online:
        print("🌐 Searching Last.fm...")
        
        # Search for artists
        artist_results = lastfm.search_artist(query, limit=5)
        
        if artist_results:
            print(f"\n🎤 Artists matching '{query}':\n")
            for i, artist in enumerate(artist_results, 1):
                print(f"  {i}. {artist['name']} ({artist['listeners']:,} listeners)")
        
        # Search for tracks
        track_results = lastfm.search_track(query, limit=5)
        
        if track_results:
            print(f"\n🎵 Tracks matching '{query}':\n")
            for i, track in enumerate(track_results, 1):
                print(f"  {i}. {track['name']} - {track['artist']}")
        
        if not artist_results and not track_results:
            print("❌ No results on Last.fm")
        else:
            print("\n💡 Tip: Use 'navigator get artist/track <name>' to download!")
    
    print("\n" + "="*60 + "\n")

def quick_download(query: str, is_artist: bool = False):
    """Quick download from search query"""
    db = Database(config.DB_PATH)
    downloader = ManualDownloader(db)
    lastfm = LastFMClient(config.LASTFM_API_KEY, config.LASTFM_USERNAME)
    
    if is_artist:
        # Search for artist
        print(f"\n🔍 Searching for artist: {query}")
        artists = lastfm.search_artist(query, limit=1)
        
        if artists:
            artist = artists[0]
            print(f"✅ Found: {artist['name']}")
            num_tracks = int(input("How many tracks to download? (default 10): ") or "10")
            downloader.download_artist_tracks(artist['name'], num_tracks)
        else:
            print("❌ Artist not found")
    else:
        # Search for track
        print(f"\n🔍 Searching for track: {query}")
        tracks = lastfm.search_track(query, limit=1)
        
        if tracks:
            track = tracks[0]
            print(f"✅ Found: {track['name']} - {track['artist']}")
            downloader.download_specific_track(track['name'], track['artist'])
        else:
            print("❌ Track not found")

def show_stats():
    """Show database statistics"""
    db = Database(config.DB_PATH)
    stats = db.get_stats()
    
    print("\n📊 Navigator Statistics")
    print("="*60)
    print(f"Total tracks discovered: {stats['total']}")
    print(f"  ⏳ Pending review: {stats['pending']}")
    print(f"  ✅ Kept: {stats['kept']}")
    print(f"  🗑️  Deleted: {stats['deleted']}")
    print(f"\n📈 Keep rate: {stats['keep_rate']:.1f}%")
    print("="*60 + "\n")

def show_navidrome_stats():
    """Show Navidrome library statistics"""
    navidrome = NavidromeClient(
        config.NAVIDROME_URL,
        config.NAVIDROME_USERNAME,
        config.NAVIDROME_PASSWORD
    )
    
    print("\n🎵 Navidrome Library Statistics")
    print("="*60 + "\n")
    
    # User info
    print("👤 User Info:")
    user = navidrome.get_user_info()
    if user:
        print(f"   Username: {user.get('username')}")
        print(f"   Admin: {'Yes' if user.get('adminRole', False) else 'No'}")
        print(f"   Last Login: {user.get('lastLoginAt', 'Unknown')}")
    
    # Library stats
    print("\n📚 Library Overview:")
    stats = navidrome.get_library_stats()
    print(f"   Artists: {stats.get('artists_count', 0)}")
    print(f"   Playlists: {stats.get('playlists_count', 0)}")
    print(f"   ⭐ Starred tracks: {stats.get('starred_count', 0)}")
    
    # Playlists
    print("\n📋 Playlists:")
    playlists = navidrome.get_all_playlists()
    if playlists:
        for i, playlist in enumerate(playlists[:10], 1):
            name = playlist.get('name', 'Unknown')
            count = playlist.get('songCount', 0)
            duration = playlist.get('duration', 0)
            duration_min = duration // 60
            print(f"   {i}. {name} ({count} songs, {duration_min} min)")
    else:
        print("   No playlists found")
    
    # Starred tracks
    print("\n⭐ Recently Starred:")
    starred = navidrome.get_starred_tracks()
    if starred:
        for i, track in enumerate(starred[:5], 1):
            print(f"   {i}. {track.get('title')} - {track.get('artist')}")
    else:
        print("   No starred tracks")
    
    print("\n" + "="*60 + "\n")

def sync_navidrome(mode: str = 'plays'):
    """Sync with Navidrome"""
    db = Database(config.DB_PATH)
    navidrome = NavidromeClient(
        config.NAVIDROME_URL,
        config.NAVIDROME_USERNAME,
        config.NAVIDROME_PASSWORD
    )
    
    sync = NavidromeSync(db, navidrome)
    
    if mode == 'plays':
        sync.sync_play_counts()
    elif mode == 'library':
        sync.import_entire_library(dry_run=False)
    elif mode == 'starred':
        sync.import_starred_tracks()
    elif mode == 'playlist':
        sync.import_playlist()
    elif mode == 'dry-run':
        sync.import_entire_library(dry_run=True)


def show_song_stats(song_query: str):
    """Show detailed stats for a specific song"""
    navidrome = NavidromeClient(
        config.NAVIDROME_URL,
        config.NAVIDROME_USERNAME,
        config.NAVIDROME_PASSWORD
    )
    db = Database(config.DB_PATH)
    
    print(f"\n🎵 Song Statistics")
    print("="*60 + "\n")
    
    # Try to get song by ID first (if it looks like an ID)
    song_found = False
    
    try:
        # Try direct ID lookup
        print(f"🔍 Looking up song by ID: {song_query}")
        result = navidrome._request('getSong', id=song_query)
        song = result.get('song')
        
        if song:
            song_found = True
            print(f"\n✅ Found in Navidrome:\n")
            print(f"   Title: {song.get('title')}")
            print(f"   Artist: {song.get('artist')}")
            print(f"   Album: {song.get('album', 'Unknown')}")
            print(f"\n📊 Stats:")
            print(f"   Play Count: {song.get('playCount', 0)}")
            print(f"   Duration: {song.get('duration', 0)} seconds ({song.get('duration', 0)//60}m {song.get('duration', 0)%60}s)")
            print(f"   Starred: {'⭐ Yes' if song.get('starred') else '❌ No'}")
            print(f"   Year: {song.get('year', 'Unknown')}")
            print(f"   Genre: {song.get('genre', 'Unknown')}")
            print(f"\n📁 File Info:")
            print(f"   Path: {song.get('path', 'Unknown')}")
            print(f"   Size: {song.get('size', 0) / 1024 / 1024:.2f} MB")
            print(f"   Bitrate: {song.get('bitRate', 0)} kbps")
            print(f"   Format: {song.get('suffix', 'Unknown')}")
            print(f"\n🆔 IDs:")
            print(f"   Song ID: {song.get('id')}")
            print(f"   Album ID: {song.get('albumId', 'N/A')}")
            print(f"   Artist ID: {song.get('artistId', 'N/A')}")
            
            # Check if in Navigator DB
            print(f"\n📚 Navigator Database:")
            nav_tracks = db.search_tracks(song.get('title', ''))
            if nav_tracks:
                for track in nav_tracks:
                    if track.navidrome_song_id == song.get('id'):
                        status_emoji = {
                            'pending': '⏳',
                            'kept': '✅',
                            'deleted': '🗑️',
                            'manual': '📌'
                        }.get(track.status, '❓')
                        print(f"   {status_emoji} Tracked by Navigator")
                        print(f"   Status: {track.status}")
                        print(f"   Discovered: {track.discovered_date.strftime('%Y-%m-%d')}")
                        print(f"   Based on: {track.based_on_track} - {track.based_on_artist}")
                        break
                else:
                    print(f"   ❌ Not tracked by Navigator")
            else:
                print(f"   ❌ Not tracked by Navigator")
    
    except Exception as e:
        # ID lookup failed, search by name instead
        pass
    
    # If ID lookup failed, search by name
    if not song_found:
        print(f"🔍 Searching Navidrome for: '{song_query}'")
        songs = navidrome.search_tracks(song_query)
        
        if not songs:
            print("❌ No songs found in Navidrome")
        else:
            print(f"\n✅ Found {len(songs)} songs:\n")
            
            for i, song in enumerate(songs[:10], 1):
                starred = '⭐' if song.get('starred') else '  '
                plays = song.get('playCount', 0)
                duration = song.get('duration', 0)
                
                print(f"{i}. {starred} {song.get('title')} - {song.get('artist')}")
                print(f"   Plays: {plays} | Duration: {duration}s ({duration//60}m {duration%60}s)")
                print(f"   Album: {song.get('album', 'Unknown')}")
                print(f"   🆔 {song.get('id')}")
                print()
            
            if len(songs) > 1:
                print("💡 To see detailed stats for a song, copy the ID and run:")
                print(f"   navigator song <song_id>")
        
        # Check Navigator database
        print("\n📚 Checking Navigator database...")
        nav_tracks = db.search_tracks(song_query)
        
        if nav_tracks:
            print(f"✅ Found {len(nav_tracks)} tracks in Navigator:\n")
            for track in nav_tracks:
                status_emoji = {
                    'pending': '⏳',
                    'kept': '✅',
                    'deleted': '🗑️',
                    'manual': '📌'
                }.get(track.status, '❓')
                
                print(f"   {status_emoji} {track.track_name} - {track.artist_name}")
                print(f"   Status: {track.status} | Plays: {track.play_count}")
                print(f"   Discovered: {track.discovered_date.strftime('%Y-%m-%d')}")
                if track.navidrome_song_id:
                    print(f"   🆔 Navidrome ID: {track.navidrome_song_id}")
                print()
        else:
            print("❌ Not found in Navigator database")
    
    print("="*60 + "\n")

def list_tracks(status: str = None, limit: int = 20):
    """List tracks from database"""
    db = Database(config.DB_PATH)
    
    print(f"\n📋 Tracks in database")
    if status:
        print(f"   Filtered by: {status}")
    print("="*60 + "\n")
    
    tracks = db.get_all_tracks(status=status, limit=limit)
    
    if not tracks:
        print("❌ No tracks found")
        return
    
    for i, track in enumerate(tracks, 1):
        status_emoji = {
            'pending': '⏳',
            'kept': '✅',
            'deleted': '🗑️',
            'manual': '📌'
        }.get(track.status, '❓')
        
        fav = '⭐' if track.favorited else '  '
        
        print(f"{i}. {status_emoji}{fav} {track.track_name} - {track.artist_name}")
        print(f"   Plays: {track.play_count} | {track.discovered_date.strftime('%Y-%m-%d')}")
    
    print(f"\n📊 Showing {len(tracks)} tracks")
    print("="*60 + "\n")

def run_daemon():
    """Run as daemon with scheduler"""
    print("🎵 Navigator - Smart Music Discovery")
    print("="*60)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60 + "\n")
    
    # Start scheduler
    scheduler = NavigatorScheduler()
    scheduler.start()
    
    print("\n✨ Navigator is running! Press Ctrl+C to stop.\n")
    
    try:
        import time
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down Navigator...")
        scheduler.stop()
        sys.exit(0)

def main():
    parser = argparse.ArgumentParser(
        description='Navigator - Music Discovery for Navidrome',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  navigator start                      # Start daemon
  navigator discover                   # Run weekly discovery
  navigator search "radiohead"         # Search database and Last.fm
  navigator download                   # Interactive download menu
  navigator get artist "akiaura"       # Quick download artist
  navigator get track "deathwish"      # Quick download track
  navigator list                       # List all tracks
  navigator list --status kept         # List kept tracks only
  navigator stats                      # Navigator statistics
  navigator navidrome                  # Navidrome library stats
  navigator song "creep"               # Get stats for specific song
  navigator song <song_id>             # Get stats by Navidrome ID
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Run daemon
    subparsers.add_parser('start', help='Start Navigator daemon')
    
    # Manual discovery
    subparsers.add_parser('discover', help='Run discovery now')
    
    # Manual cleanup
    cleanup_parser = subparsers.add_parser('cleanup', help='Run cleanup for a week')
    cleanup_parser.add_argument('week', help='Week folder (e.g., Week-2025-12-01)')
    
    # Manual download (interactive)
    subparsers.add_parser('download', help='Interactive download menu')
    
    # Quick download
    get_parser = subparsers.add_parser('get', help='Quick download artist or track')
    get_parser.add_argument('type', choices=['artist', 'track'], help='Download type')
    get_parser.add_argument('query', help='Artist/track name')
    
    # Search database
    search_parser = subparsers.add_parser('search', help='Search database and Last.fm')
    search_parser.add_argument('query', help='Search query')
    search_parser.add_argument('--local-only', action='store_true', help='Search only local database')
    
    # List tracks
    list_parser = subparsers.add_parser('list', help='List tracks in database')
    list_parser.add_argument('--status', choices=['pending', 'kept', 'deleted', 'manual'], help='Filter by status')
    list_parser.add_argument('--limit', type=int, default=20, help='Number of tracks to show')
    
    # Statistics
    subparsers.add_parser('stats', help='Navigator statistics')
    
    # Navidrome stats
    subparsers.add_parser('navidrome', help='Navidrome library statistics')
    
    # Song stats
    song_parser = subparsers.add_parser('song', help='Get stats for specific song')
    song_parser.add_argument('query', help='Song name or Navidrome ID')
    
# Sync command
    sync_parser = subparsers.add_parser('sync', help='Sync with Navidrome')
    sync_parser.add_argument('mode', 
        choices=['plays', 'library', 'starred', 'playlist', 'dry-run'],
        nargs='?',
        default='plays',
        help='Sync mode: plays (default), library (all tracks), starred, playlist, dry-run')

    
    args = parser.parse_args()
    
    if args.command == 'start':
        run_daemon()
    elif args.command == 'discover':
        run_discovery()
    elif args.command == 'cleanup':
        run_cleanup(args.week)
    elif args.command == 'download':
        run_manual_download()
    elif args.command == 'get':
        quick_download(args.query, is_artist=(args.type == 'artist'))
    elif args.command == 'search':
        search_database(args.query, search_online=not args.local_only)
    elif args.command == 'list':
        list_tracks(status=args.status, limit=args.limit)
    elif args.command == 'stats':
        show_stats()
    elif args.command == 'navidrome':
        show_navidrome_stats()
    elif args.command == 'song':
        show_song_stats(args.query)
    elif args.command == 'sync':
        sync_navidrome(mode=args.mode)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
