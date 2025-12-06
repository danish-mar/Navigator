#!/usr/bin/env python3
"""
Navigator - FastAPI Web Server
"""
import sys
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Optional, Dict
import asyncio

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, Query, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

from core.config import config
from core.database import Database
from core.discovery import DiscoveryEngine
from core.cleanup import CleanupEngine
from core.manual_download import ManualDownloader
from core.sync import NavidromeSync
from api.lastfm import LastFMClient
from api.navidrome import NavidromeClient
from utils.scheduler import NavigatorScheduler

# Initialize
app = FastAPI(title="Navigator API", version="0.1.0")


web_dir = Path(__file__).parent.parent / "web"
app.mount("/static", StaticFiles(directory=str(web_dir / "static")), name="static")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
db = Database(config.DB_PATH)
navidrome = NavidromeClient(
    config.NAVIDROME_URL,
    config.NAVIDROME_USERNAME,
    config.NAVIDROME_PASSWORD
)
lastfm = LastFMClient(config.LASTFM_API_KEY, config.LASTFM_USERNAME)
scheduler = None

# WebSocket connections for real-time updates
active_connections: List[WebSocket] = []

# --- Pydantic Models ---

class StatsResponse(BaseModel):
    total: int
    pending: int
    kept: int
    deleted: int
    manual: int
    keep_rate: float

class TrackResponse(BaseModel):
    id: int
    track_name: str
    artist_name: str
    status: str
    play_count: int
    favorited: bool
    discovered_date: str
    week_folder: str
    navidrome_song_id: Optional[str]
    file_path: Optional[str]

class ActivityItem(BaseModel):
    timestamp: str
    type: str  # discovery, cleanup, sync, download
    message: str
    icon: str

class DiscoverRequest(BaseModel):
    artist: Optional[str] = None
    track: Optional[str] = None
    limit: Optional[int] = 10

class SettingsUpdate(BaseModel):
    discovery_limit: Optional[int] = None
    keep_threshold: Optional[int] = None
    lastfm_api_key: Optional[str] = None
    lastfm_username: Optional[str] = None
    navidrome_url: Optional[str] = None
    navidrome_username: Optional[str] = None
    navidrome_password: Optional[str] = None

# --- Helper Functions ---

async def broadcast_message(message: dict):
    """Broadcast message to all connected WebSocket clients"""
    for connection in active_connections:
        try:
            await connection.send_json(message)
        except:
            active_connections.remove(connection)

def get_recent_activity() -> List[ActivityItem]:
    """Get recent activity from database and logs"""
    activities = []
    
    # Get recent tracks
    recent_tracks = db.get_all_tracks(limit=10)
    
    for track in recent_tracks[:5]:
        if track.status == "pending":
            activities.append(ActivityItem(
                timestamp=track.discovered_date.isoformat(),
                type="discovery",
                message=f"Discovered: {track.track_name} - {track.artist_name}",
                icon="📥"
            ))
        elif track.status == "kept" and track.kept_date:
            activities.append(ActivityItem(
                timestamp=track.kept_date.isoformat(),
                type="cleanup",
                message=f"Kept: {track.track_name} - {track.artist_name}",
                icon="✅"
            ))
    
    activities.sort(key=lambda x: x.timestamp, reverse=True)
    return activities[:10]

# --- API Routes ---

@app.get("/")
async def root():
    """Serve the main HTML page"""
    html_file = Path(__file__).parent.parent / "web" / "templates" / "index.html"
    if html_file.exists():
        return FileResponse(html_file)
    return {"message": "Navigator API is running. Web UI not found."}

# --- Stats Endpoints ---

@app.get("/api/stats", response_model=StatsResponse)
async def get_stats():
    """Get overall statistics"""
    stats = db.get_stats()
    
    # Add manual count
    manual_tracks = db.get_all_tracks(status="manual")
    
    return StatsResponse(
        total=stats['total'],
        pending=stats['pending'],
        kept=stats['kept'],
        deleted=stats['deleted'],
        manual=len(manual_tracks),
        keep_rate=stats['keep_rate']
    )

@app.get("/api/activity/recent")
async def get_recent_activity_endpoint():
    """Get recent activity timeline"""
    return get_recent_activity()

@app.get("/api/status")
async def get_status():
    """Get daemon status and schedule info"""
    return {
        "daemon_running": scheduler is not None,  # ✅ Just check if exists
        "next_discovery": "Sunday 9:00 AM",
        "next_cleanup": "Saturday 11:00 PM",
        "total_tracks": db.get_stats()['total'],
        "last_sync": datetime.now().isoformat()
    }


# --- Track Endpoints ---

@app.get("/api/cover/{song_id}")
async def get_album_art(song_id: str):
    """Proxy album art from Navidrome"""
    try:
        # Get cover art URL from Navidrome
        cover_url = f"{config.NAVIDROME_URL}/rest/getCoverArt?id={song_id}&size=300"
        
        # Add auth params
        import requests
        response = requests.get(cover_url, params={
            'u': navidrome.username,
            't': navidrome.token,
            's': navidrome.salt,
            'v': navidrome.api_version,
            'c': navidrome.client_name
        })
        
        if response.status_code == 200:
            from fastapi.responses import Response
            return Response(content=response.content, media_type="image/jpeg")
        else:
            # Return placeholder
            raise HTTPException(status_code=404)
    except:
        # Return SVG placeholder
        from fastapi.responses import Response
        svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="300" height="300">
            <rect fill="#313244" width="300" height="300"/>
            <text x="50%" y="50%" dominant-baseline="middle" text-anchor="middle" fill="#585b70" font-size="80">♪</text>
        </svg>'''
        return Response(content=svg, media_type="image/svg+xml")


@app.get("/api/tracks")
async def get_tracks(
    status: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0)
):
    """Get tracks with filtering and pagination"""
    
    if search:
        tracks = db.search_tracks(search)
    else:
        tracks = db.get_all_tracks(status=status, limit=limit + offset)
    
    # Apply pagination
    paginated = tracks[offset:offset + limit]
    
    return {
        "tracks": [
            TrackResponse(
                id=t.id,
                track_name=t.track_name,
                artist_name=t.artist_name,
                status=t.status,
                play_count=t.play_count,
                favorited=t.favorited,
                discovered_date=t.discovered_date.isoformat(),
                week_folder=t.week_folder,
                navidrome_song_id=t.navidrome_song_id,
                file_path=t.file_path
            )
            for t in paginated
        ],
        "total": len(tracks),
        "limit": limit,
        "offset": offset
    }

@app.get("/api/tracks/{track_id}")
async def get_track(track_id: int):
    """Get single track details"""
    track = db.get_track_by_id(track_id)
    
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")
    
    return TrackResponse(
        id=track.id,
        track_name=track.track_name,
        artist_name=track.artist_name,
        status=track.status,
        play_count=track.play_count,
        favorited=track.favorited,
        discovered_date=track.discovered_date.isoformat(),
        week_folder=track.week_folder,
        navidrome_song_id=track.navidrome_song_id,
        file_path=track.file_path
    )

@app.post("/api/tracks/{track_id}/favorite")
async def toggle_favorite(track_id: int):
    """Toggle favorite status"""
    track = db.get_track_by_id(track_id)
    
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")
    
    with db.get_session() as session:
        from core.models import DiscoveredTrack
        db_track = session.get(DiscoveredTrack, track_id)
        if db_track:
            db_track.favorited = not db_track.favorited
            session.commit()
            
            await broadcast_message({
                "type": "track_updated",
                "track_id": track_id,
                "favorited": db_track.favorited
            })
            
            return {"favorited": db_track.favorited}
    
    raise HTTPException(status_code=500, detail="Failed to update")

@app.delete("/api/tracks/{track_id}")
async def delete_track(track_id: int):
    """Delete a track"""
    track = db.get_track_by_id(track_id)
    
    if not track:
        raise HTTPException(status_code=404, detail="Track not found")
    
    # Delete file if exists
    if track.file_path:
        file_path = Path(track.file_path)
        if file_path.exists():
            file_path.unlink()
    
    # Update status
    db.update_track_status(track_id, "deleted")
    
    await broadcast_message({
        "type": "track_deleted",
        "track_id": track_id
    })
    
    return {"success": True}

# --- Discovery Endpoints ---

@app.post("/api/discover/run")
async def run_discovery(background_tasks: BackgroundTasks):
    """Trigger manual discovery"""
    
    def run_task():
        engine = DiscoveryEngine(db)
        engine.run_weekly_discovery()
    
    background_tasks.add_task(run_task)
    
    await broadcast_message({
        "type": "discovery_started",
        "message": "Discovery started"
    })
    
    return {"message": "Discovery started in background"}

@app.post("/api/discover/artist")
async def download_artist(request: DiscoverRequest, background_tasks: BackgroundTasks):
    """Download artist tracks"""
    
    if not request.artist:
        raise HTTPException(status_code=400, detail="Artist name required")
    
    def run_task():
        downloader = ManualDownloader(db)
        downloader.download_artist_tracks(request.artist, request.limit)
    
    background_tasks.add_task(run_task)
    
    return {"message": f"Downloading {request.artist}"}

@app.post("/api/discover/track")
async def download_track(request: DiscoverRequest, background_tasks: BackgroundTasks):
    """Download specific track"""
    
    if not request.artist or not request.track:
        raise HTTPException(status_code=400, detail="Artist and track name required")
    
    def run_task():
        downloader = ManualDownloader(db)
        downloader.download_specific_track(request.track, request.artist)
    
    background_tasks.add_task(run_task)
    
    return {"message": f"Downloading {request.track}"}

@app.get("/api/discover/search/artist")
async def search_artist(query: str = Query(...)):
    """Search for artists on Last.fm"""
    results = lastfm.search_artist(query, limit=10)
    return {"artists": results}

@app.get("/api/discover/search/track")
async def search_track(query: str = Query(...)):
    """Search for tracks on Last.fm"""
    results = lastfm.search_track(query, limit=10)
    return {"tracks": results}

# --- Sync Endpoints ---

@app.post("/api/sync/plays")
async def sync_play_counts(background_tasks: BackgroundTasks):
    """Sync play counts from Navidrome"""
    
    def run_task():
        sync = NavidromeSync(db, navidrome)
        sync.sync_play_counts()
    
    background_tasks.add_task(run_task)
    
    return {"message": "Syncing play counts"}

@app.post("/api/sync/library")
async def sync_library(background_tasks: BackgroundTasks):
    """Import entire Navidrome library"""
    
    def run_task():
        sync = NavidromeSync(db, navidrome)
        sync.import_entire_library()
    
    background_tasks.add_task(run_task)
    
    return {"message": "Importing library"}

@app.post("/api/sync/starred")
async def sync_starred(background_tasks: BackgroundTasks):
    """Import starred tracks"""
    
    def run_task():
        sync = NavidromeSync(db, navidrome)
        sync.import_starred_tracks()
    
    background_tasks.add_task(run_task)
    
    return {"message": "Importing starred tracks"}

# --- Cleanup Endpoints ---

@app.post("/api/cleanup/run")
async def run_cleanup(week_folder: Optional[str] = None):
    """Run cleanup for a week"""
    
    if not week_folder:
        # Get oldest pending week
        weeks = list(config.DISCOVERY_DIR.glob("Week-*"))
        if weeks:
            week_folder = sorted(weeks)[0].name
        else:
            raise HTTPException(status_code=400, detail="No weeks to clean")
    
    engine = CleanupEngine(db, navidrome)
    engine.run_cleanup(week_folder)
    
    await broadcast_message({
        "type": "cleanup_complete",
        "week": week_folder
    })
    
    return {"message": f"Cleaned up {week_folder}"}

# --- Analytics Endpoints ---

@app.get("/api/analytics/growth")
async def get_growth_data():
    """Get library growth over time"""
    # TODO: Implement proper time-series data
    return {
        "labels": ["Week 1", "Week 2", "Week 3", "Week 4"],
        "data": [850, 870, 885, 901]
    }

@app.get("/api/analytics/artists")
async def get_top_artists():
    """Get top artists by track count"""
    tracks = db.get_all_tracks(limit=1000)
    
    artist_counts = {}
    for track in tracks:
        artist_counts[track.artist_name] = artist_counts.get(track.artist_name, 0) + 1
    
    sorted_artists = sorted(artist_counts.items(), key=lambda x: x[1], reverse=True)
    
    return {
        "artists": [
            {"name": name, "count": count}
            for name, count in sorted_artists[:10]
        ]
    }

@app.get("/api/analytics/weekly")
async def get_weekly_stats():
    """Get weekly discovery statistics"""
    # TODO: Query actual weekly data from database
    return {
        "weeks": [
            {"week": "2025-12-07", "discovered": 35, "kept": 0},
            {"week": "2025-11-30", "discovered": 35, "kept": 8},
            {"week": "2025-11-23", "discovered": 35, "kept": 12},
            {"week": "2025-11-16", "discovered": 35, "kept": 15},
        ]
    }

# --- Settings Endpoints ---

@app.get("/api/settings")
async def get_settings():
    """Get current settings"""
    return {
        "discovery_limit": config.DISCOVERY_LIMIT,
        "keep_threshold": config.KEEP_THRESHOLD,
        "lastfm_username": config.LASTFM_USERNAME,
        "navidrome_url": config.NAVIDROME_URL,
        "navidrome_username": config.NAVIDROME_USERNAME,
        "music_dir": str(config.MUSIC_DIR),
        "discovery_dir": str(config.DISCOVERY_DIR),
        "rough_dir": str(config.ROUGH_DIR)
    }

@app.post("/api/settings")
async def update_settings(settings: SettingsUpdate):
    """Update settings"""
    # TODO: Implement proper settings persistence
    return {"message": "Settings updated (not persisted yet)"}

# --- Logs Endpoints ---

@app.get("/api/logs")
async def get_logs(limit: int = Query(100)):
    """Get system logs"""
    # TODO: Read from actual log file
    return {
        "logs": [
            {"timestamp": datetime.now().isoformat(), "level": "INFO", "message": "System started"},
            {"timestamp": datetime.now().isoformat(), "level": "INFO", "message": "Database connected"},
        ]
    }

# --- WebSocket ---

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket for real-time updates"""
    await websocket.accept()
    active_connections.append(websocket)
    
    try:
        while True:
            # Keep connection alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        active_connections.remove(websocket)

# --- Startup/Shutdown ---

@app.on_event("startup")
async def startup_event():
    """Start scheduler on app startup"""
    global scheduler
    scheduler = NavigatorScheduler()
    scheduler.start()
    print("🎵 Navigator API started")
    print(f"📊 Dashboard: http://localhost:8000")
    print(f"📖 API Docs: http://localhost:8000/docs")

@app.on_event("shutdown")
async def shutdown_event():
    """Stop scheduler on shutdown"""
    if scheduler:
        scheduler.stop()
    print("👋 Navigator API stopped")

# --- Main ---

if __name__ == "__main__":
    uvicorn.run(
        "server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
