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

## 🚀 Quick Start (Docker-Based)

### Prerequisites

```
# Docker & Docker Compose
# Install from: https://docs.docker.com/get-docker/

# Verify installation
docker --version
docker-compose --version
```

### Installation

```
# 1. Clone repository
git clone https://github.com/danish-mar/navigator.git
cd navigator

# 2. Setup configuration
cp .env.example .env
nano .env  # Edit with your credentials

# 3. Update docker-compose.yml with your music directory
nano docker-compose.yml
# Change: MUSIC_DIR=/path/to/your/music

# 4. Build and start
docker build -t navigator:latest .
docker-compose up -d
```

### Configuration

Edit `.env` with your details:

```
# Last.fm (Required - get from: https://www.last.fm/api/account/create)
LASTFM_API_KEY=your_api_key_here
LASTFM_USERNAME=your_username

# Navidrome (Required)
NAVIDROME_USERNAME=admin
NAVIDROME_PASSWORD=your_password

# Music Directory (on your host machine)
MUSIC_DIR=/path/to/your/music
```

**Note:** For Docker, keep these as-is (container paths):

```
NAVIDROME_URL=http://navidrome:4533
DISCOVERY_DIR=/music/Discovery
ROUGH_DIR=/music/Rough
```

### Access

**Navigator Dashboard:** http://localhost:8000  
**Navidrome:** http://localhost:4533  
**API Documentation:** http://localhost:8000/docs

### Common Commands

```
# View logs
docker-compose logs -f navigator

# Restart Navigator
docker-compose restart navigator

# Stop all services
docker-compose down

# Rebuild after code changes
docker build -t navigator:latest . && docker-compose up -d

# Access container shell
docker exec -it navigator bash
```

### For Existing Navidrome Users

Already running Navidrome? Just add Navigator:

```
# Add to your existing docker-compose.yml
docker build -t navigator:latest .
docker-compose up -d navigator
```

Make sure Navigator uses the same music volume as your Navidrome container!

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
