from datetime import datetime
from typing import Optional
from sqlalchemy import String, Integer, Float, DateTime, Text, Boolean
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class DiscoveredTrack(Base):
    __tablename__ = "discovered_tracks"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    track_name: Mapped[str] = mapped_column(String(255))
    artist_name: Mapped[str] = mapped_column(String(255))
    youtube_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    file_path: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    navidrome_song_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    # Discovery metadata
    discovered_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    week_folder: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    based_on_track: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    based_on_artist: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    similarity_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    
    # Engagement tracking
    play_count: Mapped[int] = mapped_column(Integer, default=0)
    last_played: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    favorited: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Lifecycle status
    status: Mapped[str] = mapped_column(String(20), default="pending")
    kept_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    deleted_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    def __repr__(self):
        return f"<Track {self.track_name} by {self.artist_name}>"

class WeeklyCycle(Base):
    __tablename__ = "weekly_cycles"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    week_start_date: Mapped[datetime] = mapped_column(DateTime)
    week_end_date: Mapped[datetime] = mapped_column(DateTime)
    
    tracks_discovered: Mapped[int] = mapped_column(Integer, default=0)
    tracks_downloaded: Mapped[int] = mapped_column(Integer, default=0)
    tracks_kept: Mapped[int] = mapped_column(Integer, default=0)
    tracks_deleted: Mapped[int] = mapped_column(Integer, default=0)
    
    navidrome_playlist_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    playlist_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
