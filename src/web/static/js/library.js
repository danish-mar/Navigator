import { api } from "./api.js";

export class LibraryPage {
  constructor() {
    this.currentFilter = "all";
    this.currentSearch = "";
    this.currentPage = 0;
    this.limit = 50;
    this.searchTimeout = null;
  }

  async render(container) {
    const params = {
      limit: this.limit,
      offset: this.currentPage * this.limit,
    };

    if (this.currentFilter !== "all") {
      params.status = this.currentFilter;
    }

    if (this.currentSearch) {
      params.search = this.currentSearch;
    }

    const data = await api.getTracks(params);

    container.innerHTML = `
            <div class="page-header">
                <h1 class="page-title">Library</h1>
                <p class="page-subtitle">Browse and manage your music collection</p>
            </div>

            <!-- Search & Filters -->
            <div class="card">
                <input 
                    type="text" 
                    id="library-search" 
                    class="input input-search" 
                    placeholder="Search tracks, artists, or albums..."
                    value="${this.currentSearch}"
                >
                
                <div style="display: flex; gap: 8px; margin-top: 16px; flex-wrap: wrap;">
                    <button class="btn btn-secondary filter-btn ${
                      this.currentFilter === "all" ? "active" : ""
                    }" data-filter="all">
                        All
                    </button>
                    <button class="btn btn-secondary filter-btn ${
                      this.currentFilter === "pending" ? "active" : ""
                    }" data-filter="pending">
                        ⏳ Pending
                    </button>
                    <button class="btn btn-secondary filter-btn ${
                      this.currentFilter === "kept" ? "active" : ""
                    }" data-filter="kept">
                        ✅ Kept
                    </button>
                    <button class="btn btn-secondary filter-btn ${
                      this.currentFilter === "manual" ? "active" : ""
                    }" data-filter="manual">
                        📌 Manual
                    </button>
                    <button class="btn btn-secondary filter-btn ${
                      this.currentFilter === "deleted" ? "active" : ""
                    }" data-filter="deleted">
                        🗑️ Deleted
                    </button>
                </div>
            </div>

            <!-- Tracks Container -->
            <div class="card">
                <div id="tracks-container">
                    ${this.renderTracks(data.tracks)}
                </div>

                <!-- Pagination -->
                <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 16px; padding-top: 16px; border-top: 1px solid var(--ctp-surface0);">
                    <div style="color: var(--ctp-subtext0); font-size: 14px;">
                        Showing ${data.tracks.length} of ${data.total} tracks
                    </div>
                    <div style="display: flex; gap: 8px;">
                        <button class="btn btn-secondary" id="btn-prev" ${
                          this.currentPage === 0 ? "disabled" : ""
                        }>
                            <i data-lucide="chevron-left"></i>
                            Previous
                        </button>
                        <button class="btn btn-secondary" id="btn-next" ${
                          data.offset + data.limit >= data.total
                            ? "disabled"
                            : ""
                        }>
                            Next
                            <i data-lucide="chevron-right"></i>
                        </button>
                    </div>
                </div>
            </div>
        `;

    this.attachEventListeners();
    lucide.createIcons();
  }

  renderTracks(tracks) {
    if (tracks.length === 0) {
      return '<p style="text-align: center; color: var(--ctp-overlay1); padding: 40px;">No tracks found</p>';
    }

    // Group by album if possible
    const grouped = this.groupByAlbum(tracks);

    return `
            <div class="tracks-grid">
                ${grouped.map((group) => this.renderTrackGroup(group)).join("")}
            </div>
        `;
  }

  groupByAlbum(tracks) {
    // For now, just return individual tracks
    // TODO: Implement proper album grouping when album info is available
    return tracks.map((track) => ({ tracks: [track] }));
  }

  renderTrackGroup(group) {
    const track = group.tracks[0]; // Primary track

    const statusEmojis = {
      pending: "⏳",
      kept: "✅",
      deleted: "🗑️",
      manual: "📌",
    };

    const statusColors = {
      pending: "var(--ctp-yellow)",
      kept: "var(--ctp-green)",
      deleted: "var(--ctp-red)",
      manual: "var(--ctp-blue)",
    };

    const date = new Date(track.discovered_date).toLocaleDateString();

    // Extract album name from file path or use artist name
    const albumName = this.extractAlbumName(track);

    return `
            <div class="track-card" data-track-id="${track.id}">
                <div class="track-card-art">
                    ${
                      track.navidrome_song_id
                        ? `<img src="/api/cover/${track.navidrome_song_id}" alt="Album art" onerror="this.src='data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%22100%22 height=%22100%22%3E%3Crect fill=%22%23313244%22 width=%22100%22 height=%22100%22/%3E%3Ctext x=%2250%25%22 y=%2250%25%22 dominant-baseline=%22middle%22 text-anchor=%22middle%22 fill=%22%23585b70%22 font-size=%2240%22%3E♪%3C/text%3E%3C/svg%3E'">`
                        : `<div class="track-card-art-placeholder">
                            <i data-lucide="music"></i>
                           </div>`
                    }
                </div>
                
                <div class="track-card-info">
                    <div class="track-card-header">
                        <div>
                            <div class="track-card-title">
                                ${
                                  track.favorited
                                    ? '<i data-lucide="star" style="width: 14px; height: 14px; fill: var(--ctp-yellow); color: var(--ctp-yellow);"></i> '
                                    : ""
                                }
                                ${this.escapeHtml(track.track_name)}
                            </div>
                            <div class="track-card-artist">
                                ${this.escapeHtml(track.artist_name)}
                            </div>
                            <div class="track-card-album">
                                ${this.escapeHtml(albumName)}
                            </div>
                        </div>
                        <span class="badge badge-${track.status}">
                            ${statusEmojis[track.status] || ""} ${track.status}
                        </span>
                    </div>

                    <div class="track-card-meta">
                        <div class="track-card-stat">
                            <i data-lucide="play-circle"></i>
                            <span>${track.play_count} plays</span>
                        </div>
                        <div class="track-card-stat">
                            <i data-lucide="calendar"></i>
                            <span>${date}</span>
                        </div>
                        <div class="track-card-stat">
                            <i data-lucide="folder"></i>
                            <span>${track.week_folder}</span>
                        </div>
                    </div>

                    <div class="track-card-actions">
                        <button class="btn-icon" title="Toggle favorite" data-action="favorite" data-id="${
                          track.id
                        }">
                            <i data-lucide="${
                              track.favorited ? "star" : "star"
                            }"></i>
                        </button>
                        <button class="btn-icon" title="View details" data-action="details" data-id="${
                          track.id
                        }">
                            <i data-lucide="info"></i>
                        </button>
                        <button class="btn-icon" title="Delete" data-action="delete" data-id="${
                          track.id
                        }">
                            <i data-lucide="trash-2"></i>
                        </button>
                    </div>
                </div>
            </div>
        `;
  }

  extractAlbumName(track) {
    // Try to extract album from file path
    if (track.file_path) {
      const parts = track.file_path.split("/");
      if (parts.length >= 3) {
        // Assume format: /music/Artist/Album/Track.mp3
        return parts[parts.length - 2];
      }
    }
    return track.week_folder || "Unknown Album";
  }

  attachEventListeners() {
    // Search with debounce - NO RE-RENDER, just update tracks container
    const searchInput = document.getElementById("library-search");
    searchInput.addEventListener("input", (e) => {
      clearTimeout(this.searchTimeout);
      this.currentSearch = e.target.value;
      this.currentPage = 0;

      this.searchTimeout = setTimeout(() => {
        this.updateTracksOnly();
      }, 500);
    });

    // Filters - NO RE-RENDER, just update tracks container
    document.querySelectorAll("[data-filter]").forEach((btn) => {
      btn.addEventListener("click", () => {
        this.currentFilter = btn.dataset.filter;
        this.currentPage = 0;

        // Update active state
        document
          .querySelectorAll(".filter-btn")
          .forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");

        this.updateTracksOnly();
      });
    });

    // Pagination
    document.getElementById("btn-prev")?.addEventListener("click", () => {
      if (this.currentPage > 0) {
        this.currentPage--;
        this.updateTracksOnly();
      }
    });

    document.getElementById("btn-next")?.addEventListener("click", () => {
      this.currentPage++;
      this.updateTracksOnly();
    });

    // Track actions
    this.attachTrackActions();
  }

  attachTrackActions() {
    document.querySelectorAll("[data-action]").forEach((btn) => {
      btn.addEventListener("click", async (e) => {
        e.stopPropagation();
        const action = btn.dataset.action;
        const id = parseInt(btn.dataset.id);

        if (action === "favorite") {
          await api.toggleFavorite(id);
          this.updateTracksOnly();
        } else if (action === "delete") {
          if (confirm("Delete this track?")) {
            await api.deleteTrack(id);
            this.updateTracksOnly();
          }
        } else if (action === "details") {
          // Show track details modal
          this.showTrackDetails(id);
        }
      });
    });
  }

  async updateTracksOnly() {
    const params = {
      limit: this.limit,
      offset: this.currentPage * this.limit,
    };

    if (this.currentFilter !== "all") {
      params.status = this.currentFilter;
    }

    if (this.currentSearch) {
      params.search = this.currentSearch;
    }

    const data = await api.getTracks(params);

    // Update only the tracks container
    const container = document.getElementById("tracks-container");
    container.innerHTML = this.renderTracks(data.tracks);

    // Re-attach event listeners for new tracks
    this.attachTrackActions();

    // Re-init icons
    lucide.createIcons();
  }

  async showTrackDetails(trackId) {
    const track = await api.getTrack(trackId);
    alert(
      `Track Details:\n\nTitle: ${track.track_name}\nArtist: ${
        track.artist_name
      }\nPlays: ${track.play_count}\nStatus: ${track.status}\nWeek: ${
        track.week_folder
      }\n\nFile: ${track.file_path || "N/A"}`
    );
  }

  escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
  }

  async refresh() {
    const container = document.getElementById("content");
    await this.render(container);
  }
}
