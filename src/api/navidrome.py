import hashlib
import random
import string
import requests
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from core.config import config

class NavidromeClient:
    def __init__(self, base_url: str, username: str, password: str):
        self.base_url = base_url.rstrip('/')
        self.username = username
        self.token, self.salt = self._generate_token(password)
        self.client_name = "Navigator"
        self.api_version = "1.16.1"
    
    def _generate_token(self, password: str):
        """Generate Subsonic API authentication token"""
        salt = ''.join(random.choices(string.ascii_letters + string.digits, k=12))
        token = hashlib.md5(f"{password}{salt}".encode()).hexdigest()
        return token, salt
    
    def _request(self, endpoint: str, **params):
        """Make Subsonic API request"""
        params.update({
            'u': self.username,
            't': self.token,
            's': self.salt,
            'v': self.api_version,
            'c': self.client_name,
            'f': 'json'
        })
        
        url = f"{self.base_url}/rest/{endpoint}"
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        data = response.json()
        
        if data.get('subsonic-response', {}).get('status') != 'ok':
            error = data.get('subsonic-response', {}).get('error', {})
            raise Exception(f"Navidrome API error: {error}")
        
        return data['subsonic-response']
    
    def scan_library(self):
        """Trigger library scan"""
        try:
            self._request('startScan')
            print("✅ Navidrome scan triggered")
            return True
        except Exception as e:
            print(f"❌ Scan failed: {e}")
            return False
    
    def get_scan_status(self) -> Dict:
        """Check scan status"""
        try:
            result = self._request('getScanStatus')
            return result.get('scanStatus', {})
        except Exception as e:
            print(f"❌ Failed to get scan status: {e}")
            return {}
    
    def search_tracks(self, query: str) -> List[Dict]:
        """Search for tracks"""
        try:
            result = self._request('search3', query=query)
            return result.get('searchResult3', {}).get('song', [])
        except Exception as e:
            print(f"❌ Search failed: {e}")
            return []
    
    def get_song_by_path(self, file_path: str) -> Optional[Dict]:
        """Find song by file path"""
        from pathlib import Path
        filename = Path(file_path).stem
        
        songs = self.search_tracks(filename)
        
        for song in songs:
            if file_path in song.get('path', ''):
                return song
        
        return None
    
    def create_playlist(self, name: str, song_ids: List[str]) -> Optional[str]:
        """Create playlist with songs"""
        try:
            # Create empty playlist
            result = self._request('createPlaylist', name=name)
            playlist_id = result.get('playlist', {}).get('id')
            
            if not playlist_id:
                print("❌ Failed to create playlist")
                return None
            
            # Add songs to playlist
            if song_ids:
                self._request(
                    'updatePlaylist',
                    playlistId=playlist_id,
                    songIdToAdd=song_ids
                )
            
            print(f"✅ Created playlist: {name}")
            return playlist_id
        
        except Exception as e:
            print(f"❌ Playlist creation failed: {e}")
            return None
    
    def get_play_count(self, song_id: str) -> int:
        """Get play count for a song"""
        try:
            result = self._request('getSong', id=song_id)
            song = result.get('song', {})
            return int(song.get('playCount', 0))
        except Exception as e:
            print(f"❌ Failed to get play count: {e}")
            return 0
    
    def is_favorited(self, song_id: str) -> bool:
        """Check if song is favorited"""
        try:
            result = self._request('getSong', id=song_id)
            song = result.get('song', {})
            return song.get('starred') is not None
        except Exception as e:
            return False
    
    def get_user_info(self) -> Dict:
        """Get user information"""
        try:
            result = self._request('getUser', username=self.username)
            return result.get('user', {})
        except Exception as e:
            print(f"❌ Failed to get user info: {e}")
            return {}
    
    def get_all_artists(self) -> List[Dict]:
        """Get all artists"""
        try:
            result = self._request('getArtists')
            artists = []
            for index in result.get('artists', {}).get('index', []):
                artists.extend(index.get('artist', []))
            return artists
        except Exception as e:
            print(f"❌ Failed to get artists: {e}")
            return []
    
    def get_all_playlists(self) -> List[Dict]:
        """Get all playlists"""
        try:
            result = self._request('getPlaylists')
            return result.get('playlists', {}).get('playlist', [])
        except Exception as e:
            print(f"❌ Failed to get playlists: {e}")
            return []
    
    def get_recently_played(self, count: int = 20) -> List[Dict]:
        """Get recently played tracks"""
        try:
            result = self._request('getAlbumList2', type='recent', size=count)
            return result.get('albumList2', {}).get('album', [])
        except Exception as e:
            print(f"❌ Failed to get recently played: {e}")
            return []
    
    def get_most_played(self, count: int = 20) -> List[Dict]:
        """Get most played tracks"""
        try:
            result = self._request('getAlbumList2', type='frequent', size=count)
            return result.get('albumList2', {}).get('album', [])
        except Exception as e:
            print(f"❌ Failed to get most played: {e}")
            return []
    
    def get_starred_tracks(self) -> List[Dict]:
        """Get starred/favorited tracks"""
        try:
            result = self._request('getStarred2')
            return result.get('starred2', {}).get('song', [])
        except Exception as e:
            print(f"❌ Failed to get starred tracks: {e}")
            return []
    
    def get_library_stats(self) -> Dict:
        """Get overall library statistics"""
        try:
            # Get artists count
            artists = self.get_all_artists()
            
            # Get playlists
            playlists = self.get_all_playlists()
            
            # Get starred tracks
            starred = self.get_starred_tracks()
            
            # Calculate total songs (approximate from search)
            all_songs = self.search_tracks("")  # Empty search returns some results
            
            return {
                'artists_count': len(artists),
                'playlists_count': len(playlists),
                'starred_count': len(starred),
                'sample_songs_count': len(all_songs)  # Note: This is approximate
            }
        except Exception as e:
            print(f"❌ Failed to get library stats: {e}")
            return {}

# Test function
def test_navidrome():
    client = NavidromeClient(
        config.NAVIDROME_URL,
        config.NAVIDROME_USERNAME,
        config.NAVIDROME_PASSWORD
    )
    
    print("\n=== Testing Navidrome API ===\n")
    
    # Test user info
    print("1. User Info:")
    user = client.get_user_info()
    if user:
        print(f"   Username: {user.get('username')}")
        print(f"   Admin: {user.get('adminRole', False)}")
    
    # Test library stats
    print("\n2. Library Stats:")
    stats = client.get_library_stats()
    print(f"   Artists: {stats.get('artists_count', 0)}")
    print(f"   Playlists: {stats.get('playlists_count', 0)}")
    print(f"   Starred: {stats.get('starred_count', 0)}")
    
    # Test playlists
    print("\n3. Playlists:")
    playlists = client.get_all_playlists()
    for i, playlist in enumerate(playlists[:5], 1):
        print(f"   {i}. {playlist.get('name')} ({playlist.get('songCount', 0)} songs)")
    
    # Test starred
    print("\n4. Starred Tracks:")
    starred = client.get_starred_tracks()
    for i, track in enumerate(starred[:5], 1):
        print(f"   {i}. {track.get('title')} - {track.get('artist')}")

if __name__ == "__main__":
    test_navidrome()
