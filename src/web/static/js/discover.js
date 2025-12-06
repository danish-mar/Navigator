import { api } from "./api.js";

export class DiscoverPage {
  constructor() {
    this.searchResults = { artists: [], tracks: [] };
    this.searchTimeout = null;
  }

  async render(container) {
    container.innerHTML = `
            <div class="page-header">
                <h1 class="page-title">Discover Music</h1>
                <p class="page-subtitle">Find and download new music</p>
            </div>

            <!-- Manual Discovery -->
            <div class="card">
                <div class="card-header">
                    <h3 class="card-title">
                        <i data-lucide="download"></i>
                        Download Music
                    </h3>
                </div>

                <div class="input-group">
                    <label class="input-label">Search Artist or Track</label>
                    <input 
                        type="text" 
                        id="discover-search" 
                        class="input input-search" 
                        placeholder="Search Last.fm..."
                    >
                </div>

                <div id="search-results" style="margin-top: 16px;"></div>
            </div>

            <!-- Automated Discovery -->
            <div class="card">
                <div class="card-header">
                    <h3 class="card-title">
                        <i data-lucide="calendar"></i>
                        Scheduled Discovery
                    </h3>
                </div>
                <p style="color: var(--ctp-subtext0); margin-bottom: 16px;">
                    Next automated discovery: <strong>Sunday, 9:00 AM</strong>
                </p>
                <button class="btn btn-primary" id="btn-run-discovery">
                    <i data-lucide="play"></i>
                    Run Discovery Now
                </button>
            </div>
        `;

    this.attachEventListeners();
    lucide.createIcons();
  }

  attachEventListeners() {
    const searchInput = document.getElementById("discover-search");

    // Search with debounce - doesn't lose focus
    searchInput.addEventListener("input", (e) => {
      clearTimeout(this.searchTimeout);
      const query = e.target.value;

      this.searchTimeout = setTimeout(() => {
        this.search(query);
      }, 500);
    });

    document
      .getElementById("btn-run-discovery")
      .addEventListener("click", async () => {
        try {
          await api.runDiscovery();
          this.showToast(
            "Discovery started! Check logs for progress.",
            "success"
          );
        } catch (error) {
          this.showToast("Failed to start discovery", "error");
        }
      });
  }

  async search(query) {
    const resultsContainer = document.getElementById("search-results");

    if (!query || query.length < 2) {
      resultsContainer.innerHTML = "";
      return;
    }

    // Show loading
    resultsContainer.innerHTML =
      '<p style="text-align: center; color: var(--ctp-overlay1); padding: 20px;">Searching...</p>';

    try {
      const [artistResults, trackResults] = await Promise.all([
        api.searchArtists(query),
        api.searchTracks(query),
      ]);

      this.displayResults(artistResults.artists, trackResults.tracks);
    } catch (error) {
      console.error("Search failed:", error);
      resultsContainer.innerHTML =
        '<p style="text-align: center; color: var(--ctp-red); padding: 20px;">Search failed. Try again.</p>';
    }
  }

  displayResults(artists, tracks) {
    const container = document.getElementById("search-results");

    let html = "";

    if (artists.length > 0) {
      html += `
                <h4 style="margin-bottom: 12px; color: var(--ctp-subtext1);">
                    <i data-lucide="mic" style="width: 16px; height: 16px;"></i>
                    Artists
                </h4>
                <div style="display: flex; flex-direction: column; gap: 8px; margin-bottom: 24px;">
                    ${artists
                      .map(
                        (artist) => `
                        <div class="search-result-item">
                            <div>
                                <strong>${this.escapeHtml(artist.name)}</strong>
                                <div style="font-size: 12px; color: var(--ctp-overlay1);">${artist.listeners.toLocaleString()} listeners</div>
                            </div>
                            <button class="btn btn-primary" data-action="download-artist" data-name="${this.escapeHtml(
                              artist.name
                            )}">
                                <i data-lucide="download"></i>
                                Download
                            </button>
                        </div>
                    `
                      )
                      .join("")}
                </div>
            `;
    }

    if (tracks.length > 0) {
      html += `
                <h4 style="margin-bottom: 12px; color: var(--ctp-subtext1);">
                    <i data-lucide="music" style="width: 16px; height: 16px;"></i>
                    Tracks
                </h4>
                <div style="display: flex; flex-direction: column; gap: 8px;">
                    ${tracks
                      .map(
                        (track) => `
                        <div class="search-result-item">
                            <div>
                                <strong>${this.escapeHtml(track.name)}</strong>
                                <div style="font-size: 12px; color: var(--ctp-overlay1);">${this.escapeHtml(
                                  track.artist
                                )}</div>
                            </div>
                            <button class="btn btn-primary" data-action="download-track" data-artist="${this.escapeHtml(
                              track.artist
                            )}" data-track="${this.escapeHtml(track.name)}">
                                <i data-lucide="download"></i>
                                Download
                            </button>
                        </div>
                    `
                      )
                      .join("")}
                </div>
            `;
    }

    if (artists.length === 0 && tracks.length === 0) {
      html =
        '<p style="text-align: center; color: var(--ctp-overlay1); padding: 20px;">No results found</p>';
    }

    container.innerHTML = html;

    // Re-init icons
    lucide.createIcons();

    // Attach download handlers
    this.attachDownloadHandlers();
  }

  attachDownloadHandlers() {
    // Download artist
    document
      .querySelectorAll('[data-action="download-artist"]')
      .forEach((btn) => {
        btn.addEventListener("click", async (e) => {
          const artist = btn.dataset.name;
          const limit = prompt("How many tracks to download?", "10");

          if (limit && parseInt(limit) > 0) {
            try {
              btn.disabled = true;
              btn.innerHTML = '<i data-lucide="loader"></i> Downloading...';
              lucide.createIcons();

              await api.downloadArtist(artist, parseInt(limit));
              this.showToast(`Downloading ${artist}...`, "success");

              btn.innerHTML = '<i data-lucide="check"></i> Started';
              lucide.createIcons();
            } catch (error) {
              this.showToast("Download failed", "error");
              btn.disabled = false;
              btn.innerHTML = '<i data-lucide="download"></i> Download';
              lucide.createIcons();
            }
          }
        });
      });

    // Download track
    document
      .querySelectorAll('[data-action="download-track"]')
      .forEach((btn) => {
        btn.addEventListener("click", async (e) => {
          const artist = btn.dataset.artist;
          const track = btn.dataset.track;

          try {
            btn.disabled = true;
            btn.innerHTML = '<i data-lucide="loader"></i> Downloading...';
            lucide.createIcons();

            await api.downloadTrack(artist, track);
            this.showToast(`Downloading ${track}...`, "success");

            btn.innerHTML = '<i data-lucide="check"></i> Started';
            lucide.createIcons();
          } catch (error) {
            this.showToast("Download failed", "error");
            btn.disabled = false;
            btn.innerHTML = '<i data-lucide="download"></i> Download';
            lucide.createIcons();
          }
        });
      });
  }

  escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
  }

  showToast(message, type) {
    // Use app's toast system
    const event = new CustomEvent("show-toast", {
      detail: { message, type },
    });
    window.dispatchEvent(event);
  }

  async refresh() {
    const container = document.getElementById("content");
    await this.render(container);
  }
}
