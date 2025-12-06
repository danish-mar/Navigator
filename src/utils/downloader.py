import yt_dlp
from pathlib import Path
from typing import Optional, Dict
from core.config import config


class YouTubeDownloader:
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def search(self, query: str) -> Optional[str]:
        """Search YouTube and return first result URL with duration check"""
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                search_query = f"ytsearch5:{query}"
                result = ydl.extract_info(search_query, download=False)
                
                if result and 'entries' in result and result['entries']:
                    # Find first video under 10 minutes (600 seconds)
                    for video in result['entries']:
                        duration = video.get('duration', 0)
                        
                        if duration and duration <= 600:
                            return f"https://youtube.com/watch?v={video['id']}"
                    
                    print(f"   ⚠️  All results too long, using first one anyway")
                    return f"https://youtube.com/watch?v={result['entries'][0]['id']}"
                    
        except Exception as e:
            print(f"❌ Search error for '{query}': {e}")
        
        return None
    
    def download(self, youtube_url: str, artist: str, track: str) -> Optional[Path]:
        """Download track from YouTube with album art"""
        # Clean filenames
        safe_artist = "".join(c for c in artist if c.isalnum() or c in (' ', '-', '_')).strip()
        safe_track = "".join(c for c in track if c.isalnum() or c in (' ', '-', '_')).strip()
        
        ydl_opts = {
            'format': 'bestaudio/best',
            'postprocessors': [
                {
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '320',
                },
                {
                    'key': 'EmbedThumbnail',  # ✅ Embed the thumbnail
                    'already_have_thumbnail': False
                },
                {
                    'key': 'FFmpegMetadata',
                    'add_metadata': True,
                }
            ],
            'outtmpl': str(self.output_dir / f'{safe_artist} - {safe_track}.%(ext)s'),
            'quiet': True,
            'no_warnings': True,
            
            # ✅ ENABLE thumbnail download and embedding
            'writethumbnail': True,
            'embedthumbnail': True,
            
            # Additional metadata
            'postprocessor_args': [
                '-metadata', f'artist={artist}',
                '-metadata', f'title={track}',
            ],
            
            # Skip if too long
            'match_filter': lambda info: None if info.get('duration', 0) <= 600 else 'Video too long'
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                print(f"   📥 Downloading: {track} - {artist}")
                info = ydl.extract_info(youtube_url, download=False)
                
                # Check duration before downloading
                duration = info.get('duration', 0)
                if duration > 600:
                    print(f"   ⚠️  Skipping: Video too long ({duration//60}m {duration%60}s)")
                    return None
                
                ydl.download([youtube_url])
                
                output_file = self.output_dir / f"{safe_artist} - {safe_track}.mp3"
                
                # Clean up leftover thumbnail files (after embedding)
                for ext in ['webp', 'jpg', 'png', 'jpeg']:
                    for thumb in self.output_dir.glob(f"*.{ext}"):
                        thumb.unlink()
                
                if output_file.exists():
                    print(f"   🎨 Album art embedded")
                    return output_file
                else:
                    return None
        
        except Exception as e:
            if "Video too long" in str(e):
                print(f"   ⚠️  Skipped: Too long")
            else:
                print(f"   ❌ Download failed: {e}")
            return None
    
    def download_track(self, track_name: str, artist_name: str) -> Optional[Dict]:
        """Search and download a track"""
        # Better search query
        query = f"{artist_name} {track_name} official audio"
        youtube_url = self.search(query)
        
        if not youtube_url:
            query = f"{artist_name} {track_name} audio"
            youtube_url = self.search(query)
        
        if not youtube_url:
            print(f"   ❌ Not found on YouTube: {track_name}")
            return None
        
        # Download
        file_path = self.download(youtube_url, artist_name, track_name)
        
        if file_path:
            return {
                'youtube_url': youtube_url,
                'file_path': str(file_path)
            }
        
        return None


# Test function
def test_downloader():
    from datetime import datetime
    
    test_dir = config.DISCOVERY_DIR / f"test-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    downloader = YouTubeDownloader(test_dir)
    
    print("\n=== Testing YouTube Downloader ===\n")
    
    # Test track
    result = downloader.download_track("Lose Yourself", "Eminem")
    
    if result:
        print(f"\n✅ Download successful!")
        print(f"   File: {result['file_path']}")
        print(f"   URL: {result['youtube_url']}")
        
        # Check if album art is embedded
        import subprocess
        try:
            output = subprocess.check_output([
                'ffprobe', '-v', 'error', 
                '-show_entries', 'stream=codec_name',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                result['file_path']
            ], text=True)
            
            if 'mjpeg' in output or 'png' in output:
                print(f"   🎨 Album art: ✅ Embedded")
            else:
                print(f"   🎨 Album art: ❌ Not found")
                print(f"   Codecs: {output.strip()}")
        except:
            pass
    else:
        print("\n❌ Download failed")


if __name__ == "__main__":
    test_downloader()
