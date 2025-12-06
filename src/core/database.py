from pathlib import Path
from typing import List, Optional
from datetime import datetime
from sqlalchemy import create_engine, select, or_, and_
from sqlalchemy.orm import Session

from core.models import Base, DiscoveredTrack, WeeklyCycle

class Database:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(exist_ok=True, parents=True)
        
        self.engine = create_engine(f"sqlite:///{db_path}")
        Base.metadata.create_all(self.engine)
    
    def get_session(self) -> Session:
        return Session(self.engine)
    
    def add_track(self, track_data: dict) -> DiscoveredTrack:
        """Add discovered track"""
        with self.get_session() as session:
            # Check if exists
            stmt = select(DiscoveredTrack).where(
                DiscoveredTrack.track_name == track_data['track_name'],
                DiscoveredTrack.artist_name == track_data['artist_name']
            )
            existing = session.scalar(stmt)
            
            if existing:
                return existing
            
            track = DiscoveredTrack(**track_data)
            session.add(track)
            session.commit()
            session.refresh(track)
            return track
    
    def search_tracks(self, query: str) -> List[DiscoveredTrack]:
        """Search for tracks by name or artist"""
        with self.get_session() as session:
            search_pattern = f"%{query}%"
            stmt = select(DiscoveredTrack).where(
                or_(
                    DiscoveredTrack.track_name.ilike(search_pattern),
                    DiscoveredTrack.artist_name.ilike(search_pattern)
                )
            ).order_by(DiscoveredTrack.discovered_date.desc())
            
            return list(session.scalars(stmt).all())
    
    def search_by_artist(self, artist_name: str) -> List[DiscoveredTrack]:
        """Get all tracks by an artist"""
        with self.get_session() as session:
            stmt = select(DiscoveredTrack).where(
                DiscoveredTrack.artist_name.ilike(f"%{artist_name}%")
            ).order_by(DiscoveredTrack.discovered_date.desc())
            
            return list(session.scalars(stmt).all())
    
    def search_by_track_name(self, track_name: str) -> List[DiscoveredTrack]:
        """Get all tracks matching name"""
        with self.get_session() as session:
            stmt = select(DiscoveredTrack).where(
                DiscoveredTrack.track_name.ilike(f"%{track_name}%")
            ).order_by(DiscoveredTrack.discovered_date.desc())
            
            return list(session.scalars(stmt).all())
    
    def get_track_by_id(self, track_id: int) -> Optional[DiscoveredTrack]:
        """Get specific track by ID"""
        with self.get_session() as session:
            return session.get(DiscoveredTrack, track_id)
    
    def get_all_tracks(self, status: Optional[str] = None, limit: int = 100) -> List[DiscoveredTrack]:
        """Get all tracks, optionally filtered by status"""
        with self.get_session() as session:
            stmt = select(DiscoveredTrack)
            
            if status:
                stmt = stmt.where(DiscoveredTrack.status == status)
            
            stmt = stmt.order_by(DiscoveredTrack.discovered_date.desc()).limit(limit)
            
            return list(session.scalars(stmt).all())
    
    def get_pending_tracks(self, week_folder: str) -> List[DiscoveredTrack]:
        """Get pending tracks for week"""
        with self.get_session() as session:
            stmt = select(DiscoveredTrack).where(
                DiscoveredTrack.status == "pending",
                DiscoveredTrack.week_folder == week_folder
            )
            return list(session.scalars(stmt).all())
    
    def update_track_status(self, track_id: int, status: str):
        """Update track status"""
        with self.get_session() as session:
            track = session.get(DiscoveredTrack, track_id)
            if track:
                track.status = status
                if status == "kept":
                    track.kept_date = datetime.now()
                elif status == "deleted":
                    track.deleted_date = datetime.now()
                session.commit()
    
    def get_stats(self) -> dict:
        """Get overall statistics"""
        with self.get_session() as session:
            total = session.query(DiscoveredTrack).count()
            pending = session.query(DiscoveredTrack).filter_by(status="pending").count()
            kept = session.query(DiscoveredTrack).filter_by(status="kept").count()
            deleted = session.query(DiscoveredTrack).filter_by(status="deleted").count()
            
            return {
                'total': total,
                'pending': pending,
                'kept': kept,
                'deleted': deleted,
                'keep_rate': (kept / total * 100) if total > 0 else 0
            }
    
    def create_cycle(self, week_start: datetime, week_end: datetime) -> WeeklyCycle:
        """Create weekly cycle"""
        with self.get_session() as session:
            cycle = WeeklyCycle(
                week_start_date=week_start,
                week_end_date=week_end
            )
            session.add(cycle)
            session.commit()
            session.refresh(cycle)
            return cycle
    
    def close(self):
        """Close database connection"""
        self.engine.dispose()
