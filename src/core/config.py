import os
from pathlib import Path
from dotenv import load_dotenv


# Load .env file
load_dotenv()


class Config:
    # Last.fm
    LASTFM_API_KEY = os.getenv('LASTFM_API_KEY', '')
    LASTFM_USERNAME = os.getenv('LASTFM_USERNAME', '')
    
    # Navidrome
    NAVIDROME_URL = os.getenv('NAVIDROME_URL', 'http://localhost:4533')
    NAVIDROME_USERNAME = os.getenv('NAVIDROME_USERNAME', 'admin')
    NAVIDROME_PASSWORD = os.getenv('NAVIDROME_PASSWORD', '')
    
    # Detect if running in Docker
    IS_DOCKER = os.path.exists('/.dockerenv') or os.getenv('DOCKER_CONTAINER', False)
    
    # Paths - Docker vs Local defaults
    if IS_DOCKER:
        # Docker defaults (absolute paths matching mount points)
        MUSIC_DIR = Path(os.getenv('MUSIC_DIR', '/music'))
        DISCOVERY_DIR = Path(os.getenv('DISCOVERY_DIR', '/music/Discovery'))
        ROUGH_DIR = Path(os.getenv('ROUGH_DIR', '/music/Rough'))
        DB_PATH = Path(os.getenv('DB_PATH', '/data/navigator.db'))
    else:
        # Local development defaults (relative paths)
        MUSIC_DIR = Path(os.getenv('MUSIC_DIR', './music'))
        DISCOVERY_DIR = Path(os.getenv('DISCOVERY_DIR', './music/Discovery'))
        ROUGH_DIR = Path(os.getenv('ROUGH_DIR', './music/Rough'))
        DB_PATH = Path(os.getenv('DB_PATH', './data/navigator.db'))
    
    # Discovery Settings
    DISCOVERY_LIMIT = int(os.getenv('DISCOVERY_LIMIT', 25))
    KEEP_THRESHOLD = int(os.getenv('KEEP_THRESHOLD', 5))
    
    def __init__(self):
        # Create directories if they don't exist
        self.DISCOVERY_DIR.mkdir(parents=True, exist_ok=True)
        self.ROUGH_DIR.mkdir(parents=True, exist_ok=True)
        self.DB_PATH.parent.mkdir(parents=True, exist_ok=True)


config = Config()
