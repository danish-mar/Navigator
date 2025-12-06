import requests
import time
from typing import List, Dict, Optional
from core.config import config

class LastFMClient:
    BASE_URL = "https://ws.audioscrobbler.com/2.0/"
    
    def __init__(self, api_key: str, username: str):
        self.api_key = api_key
        self.username = username
    
    def _request(self, method: str, **params) -> dict:
        """Make API request"""
        params.update({
            'method': method,
            'api_key': self.api_key,
            'format': 'json'
        })
        
        response = requests.get(self.BASE_URL, params=params)
        response.raise_for_status()
        return response.json()
    
    def get_top_tracks(self, period: str = '7day', limit: int = 10) -> List[Dict]:
        """Get user's top tracks"""
        try:
            data = self._request(
                'user.gettoptracks',
                user=self.username,
                period=period,
                limit=limit
            )
            
            tracks = data.get('toptracks', {}).get('track', [])
            return [
                {
                    'name': track['name'],
                    'artist': track['artist']['name'],
                    'playcount': int(track.get('playcount', 0))
                }
                for track in tracks
            ]
        except Exception as e:
            print(f"❌ Error fetching top tracks: {e}")
            return []
    
    def get_similar_tracks(self, artist: str, track: str, limit: int = 5) -> List[Dict]:
        """Get similar tracks"""
        try:
            data = self._request(
                'track.getsimilar',
                artist=artist,
                track=track,
                limit=limit
            )
            
            similar = data.get('similartracks', {}).get('track', [])
            return [
                {
                    'name': s['name'],
                    'artist': s['artist']['name'],
                    'match': float(s.get('match', 0))
                }
                for s in similar
            ]
        except Exception as e:
            print(f"❌ Error fetching similar tracks for {track}: {e}")
            return []
    
    def search_artist(self, artist_name: str, limit: int = 10) -> List[Dict]:
        """Search for artists by name"""
        try:
            data = self._request(
                'artist.search',
                artist=artist_name,
                limit=limit
            )
            
            results = data.get('results', {}).get('artistmatches', {}).get('artist', [])
            
            return [
                {
                    'name': artist['name'],
                    'listeners': int(artist.get('listeners', 0)),
                    'url': artist.get('url', '')
                }
                for artist in results
            ]
        except Exception as e:
            print(f"❌ Error searching for artist: {e}")
            return []
    
    def get_artist_top_tracks(self, artist_name: str, limit: int = 10) -> List[Dict]:
        """Get top tracks for an artist"""
        try:
            data = self._request(
                'artist.gettoptracks',
                artist=artist_name,
                limit=limit
            )
            
            tracks = data.get('toptracks', {}).get('track', [])
            return [
                {
                    'name': track['name'],
                    'artist': artist_name,
                    'playcount': int(track.get('playcount', 0)),
                    'listeners': int(track.get('listeners', 0))
                }
                for track in tracks
            ]
        except Exception as e:
            print(f"❌ Error fetching artist top tracks: {e}")
            return []
    
    def search_track(self, track_name: str, limit: int = 10) -> List[Dict]:
        """Search for tracks by name"""
        try:
            data = self._request(
                'track.search',
                track=track_name,
                limit=limit
            )
            
            results = data.get('results', {}).get('trackmatches', {}).get('track', [])
            
            return [
                {
                    'name': track['name'],
                    'artist': track['artist'],
                    'listeners': int(track.get('listeners', 0)),
                    'url': track.get('url', '')
                }
                for track in results
            ]
        except Exception as e:
            print(f"❌ Error searching for track: {e}")
            return []
    
    def get_recommendations(self, top_tracks_limit: int = 5, similar_per_track: int = 5) -> List[Dict]:
        """Get recommendations based on listening history"""
        print(f"🎵 Fetching top {top_tracks_limit} tracks from Last.fm...")
        top_tracks = self.get_top_tracks(limit=top_tracks_limit)
        
        if not top_tracks:
            print("❌ No listening history found!")
            return []
        
        recommendations = []
        seen = set()
        
        for track in top_tracks:
            print(f"   🔍 Finding similar to: {track['name']} - {track['artist']}")
            similar = self.get_similar_tracks(track['artist'], track['name'], limit=similar_per_track)
            
            for sim in similar:
                key = f"{sim['artist']}|{sim['name']}"
                if key not in seen:
                    recommendations.append({
                        'track_name': sim['name'],
                        'artist_name': sim['artist'],
                        'similarity_score': sim['match'],
                        'based_on_track': track['name'],
                        'based_on_artist': track['artist']
                    })
                    seen.add(key)
            
            time.sleep(0.5)  # Rate limiting
        
        print(f"✅ Found {len(recommendations)} unique recommendations")
        return recommendations[:config.DISCOVERY_LIMIT]

# Test function
def test_lastfm():
    client = LastFMClient(config.LASTFM_API_KEY, config.LASTFM_USERNAME)
    
    print("\n=== Testing Last.fm API ===\n")
    
    # Test artist search
    print("1. Searching for artists...")
    artists = client.search_artist("Radiohead", limit=3)
    for i, artist in enumerate(artists, 1):
        print(f"  {i}. {artist['name']} ({artist['listeners']} listeners)")
    
    # Test artist top tracks
    if artists:
        print(f"\n2. Top tracks for {artists[0]['name']}:")
        tracks = client.get_artist_top_tracks(artists[0]['name'], limit=5)
        for i, track in enumerate(tracks, 1):
            print(f"  {i}. {track['name']}")
    
    # Test track search
    print("\n3. Searching for tracks...")
    search_results = client.search_track("Creep", limit=3)
    for i, track in enumerate(search_results, 1):
        print(f"  {i}. {track['name']} - {track['artist']}")
    
    # Test recommendations
    print("\n4. Getting recommendations...")
    recs = client.get_recommendations(top_tracks_limit=2, similar_per_track=3)
    print(f"\nFound {len(recs)} recommendations")

if __name__ == "__main__":
    test_lastfm()
