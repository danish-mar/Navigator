<div align="center">

# 🎵 Navigator

**Smart Music Discovery & Management System**

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688.svg?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-red.svg?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlalchemy.org/)
[![License](https://img.shields.io/badge/license-MIT-purple.svg?style=for-the-badge)](LICENSE)

**Build a music library that grows with you • Powered by Last.fm & Navidrome**

[Features](#-features) • [Quick Start](#-quick-start) • [Usage](#-usage) • [Screenshots](#-screenshots)

</div>

---

## ✨ Features

🔍 **Smart Discovery** - Automatically finds new music from your Last.fm recommendations every week  
📥 **YouTube Integration** - Downloads tracks with album art embedded  
🎨 **Beautiful Dashboard** - Modern web UI with Catppuccin theme  
🎯 **Intelligent Cleanup** - Keeps tracks you actually listen to, removes the rest  
🔄 **Navidrome Sync** - Two-way sync with your music server  
📊 **Analytics** - Track your library growth and listening habits  
⏰ **Scheduled Tasks** - Set it and forget it automation

---

## 🚀 Quick Start

### Prerequisites

```
# Python 3.11+, ffmpeg, yt-dlp
sudo apt install python3 python3-pip ffmpeg
```

### Installation

```
# Clone repository
git clone https://github.com/yourusername/navigator.git
cd navigator

# Install dependencies
pip install uv
uv sync

# Setup configuration
cp .env.example .env
nano .env  # Edit with your API keys
```

### Configuration

```
# Last.fm (Required)
LASTFM_API_KEY=your_api_key_here
LASTFM_USERNAME=your_username

# Navidrome (Optional)
NAVIDROME_URL=http://localhost:4533
NAVIDROME_USERNAME=admin
NAVIDROME_PASSWORD=your_password

# Directories
MUSIC_DIR=/path/to/music
DISCOVERY_DIR=/path/to/music/Discovery
```

### Run

```
# Start the web server
uv run src/api/server.py

# Or run CLI commands
uv run navigator discover    # Run discovery now
uv run navigator cleanup     # Run cleanup now
uv run navigator sync        # Sync with Navidrome
```

**Web UI:** http://localhost:8000

---

## 🎯 Usage

### Automated Mode

Navigator runs automatically:

- **Sundays 9 AM** - Discovers 25 new tracks
- **Saturdays 11 PM** - Cleans up old tracks based on play counts

### Manual Mode

Use the web UI to:

- Search and download specific tracks/artists
- Browse your library with album art
- View analytics and insights
- Manage settings

---

## 📁 Project Structure

```
navigator/
├── src/
│   ├── core/           # Core logic (discovery, cleanup, sync)
│   ├── api/            # FastAPI server & client APIs
│   ├── utils/          # Utilities (downloader, scheduler)
│   └── web/            # Frontend (HTML/CSS/JS)
├── data/               # Database & logs
└── music/
    └── Discovery/      # Downloaded tracks organized by week
```

---

## 🎨 Screenshots

<div align="center">

### Dashboard

![Dashboard](docs/screenshots/dashboard.png)

### Library View

![Library](docs/screenshots/library.png)

### Analytics

![Analytics](docs/screenshots/analytics.png)

</div>

---

## 🛠️ Tech Stack

**Backend:** FastAPI • SQLAlchemy • APScheduler  
**Frontend:** Vanilla JS • Lucide Icons • Chart.js  
**APIs:** Last.fm • Navidrome • YouTube (yt-dlp)  
**Database:** SQLite  
**Theme:** Catppuccin Mocha 🎨

---

## 📝 How It Works

1. **Discovery** - Fetches your Last.fm recommendations
2. **Download** - Searches YouTube and downloads MP3 with album art
3. **Track** - Monitors play counts via Navidrome
4. **Cleanup** - After 2 weeks, keeps tracks with 5+ plays, deletes the rest
5. **Sync** - Updates play counts and starred tracks

---

## 🤝 Contributing

Contributions welcome! Feel free to open issues or submit PRs.

---

## 📜 License

MIT License - see [LICENSE](LICENSE) for details

---

## 🙏 Acknowledgments

- [Last.fm](https://last.fm) for music discovery API
- [Navidrome](https://navidrome.org) for music streaming
- [Catppuccin](https://catppuccin.com) for the beautiful theme
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) for YouTube downloads

---

<div align="center">

**Built with 💜 by [Denizuh](https://github.com/danish-mar)**

⭐ Star this repo if you found it helpful!

</div>
