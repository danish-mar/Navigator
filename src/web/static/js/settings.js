import { api } from "./api.js";

export class SettingsPage {
  async render(container) {
    const settings = await api.getSettings();

    container.innerHTML = `
            <div class="page-header">
                <h1 class="page-title">Settings</h1>
                <p class="page-subtitle">Configure Navigator</p>
            </div>

            <!-- General Settings -->
            <div class="card">
                <div class="card-header">
                    <h3 class="card-title">
                        <i data-lucide="sliders"></i>
                        Discovery Settings
                    </h3>
                </div>

                <div class="input-group">
                    <label class="input-label">Tracks per week</label>
                    <input 
                        type="number" 
                        id="setting-discovery-limit" 
                        class="input" 
                        value="${settings.discovery_limit}"
                        min="10" 
                        max="50"
                    >
                    <small style="color: var(--ctp-overlay1); display: block; margin-top: 4px;">
                        Number of tracks to discover each week (10-50)
                    </small>
                </div>

                <div class="input-group">
                    <label class="input-label">Keep threshold</label>
                    <input 
                        type="number" 
                        id="setting-keep-threshold" 
                        class="input" 
                        value="${settings.keep_threshold}"
                        min="1" 
                        max="20"
                    >
                    <small style="color: var(--ctp-overlay1); display: block; margin-top: 4px;">
                        Minimum plays to keep a track (recommended: 5)
                    </small>
                </div>

                <button class="btn btn-primary" id="btn-save-general">
                    <i data-lucide="save"></i>
                    Save Changes
                </button>
            </div>

            <!-- Last.fm Integration -->
            <div class="card">
                <div class="card-header">
                    <h3 class="card-title">
                        <i data-lucide="radio"></i>
                        Last.fm Integration
                    </h3>
                </div>

                <div class="input-group">
                    <label class="input-label">Username</label>
                    <input 
                        type="text" 
                        id="setting-lastfm-username" 
                        class="input" 
                        value="${settings.lastfm_username || ""}"
                    >
                </div>

                <div class="input-group">
                    <label class="input-label">API Key</label>
                    <input 
                        type="password" 
                        id="setting-lastfm-api-key" 
                        class="input" 
                        placeholder="Enter Last.fm API key"
                    >
                    <small style="color: var(--ctp-overlay1); display: block; margin-top: 4px;">
                        Get your API key from <a href="https://www.last.fm/api/account/create" target="_blank" style="color: var(--ctp-blue);">Last.fm API</a>
                    </small>
                </div>

                <button class="btn btn-primary" id="btn-test-lastfm">
                    <i data-lucide="check-circle"></i>
                    Test Connection
                </button>
            </div>

            <!-- Navidrome Integration -->
            <div class="card">
                <div class="card-header">
                    <h3 class="card-title">
                        <i data-lucide="music"></i>
                        Navidrome Integration
                    </h3>
                </div>

                <div class="input-group">
                    <label class="input-label">Server URL</label>
                    <input 
                        type="text" 
                        id="setting-navidrome-url" 
                        class="input" 
                        value="${settings.navidrome_url || ""}"
                        placeholder="http://localhost:4533"
                    >
                </div>

                <div class="input-group">
                    <label class="input-label">Username</label>
                    <input 
                        type="text" 
                        id="setting-navidrome-username" 
                        class="input" 
                        value="${settings.navidrome_username || ""}"
                    >
                </div>

                <div class="input-group">
                    <label class="input-label">Password</label>
                    <input 
                        type="password" 
                        id="setting-navidrome-password" 
                        class="input" 
                        placeholder="Enter password"
                    >
                </div>

                <button class="btn btn-primary" id="btn-test-navidrome">
                    <i data-lucide="check-circle"></i>
                    Test Connection
                </button>
            </div>

            <!-- File Paths -->
            <div class="card">
                <div class="card-header">
                    <h3 class="card-title">
                        <i data-lucide="folder"></i>
                        Directories
                    </h3>
                </div>

                <div class="input-group">
                    <label class="input-label">Music Directory</label>
                    <input 
                        type="text" 
                        id="setting-music-dir" 
                        class="input" 
                        value="${settings.music_dir || ""}"
                        readonly
                    >
                </div>

                <div class="input-group">
                    <label class="input-label">Discovery Directory</label>
                    <input 
                        type="text" 
                        id="setting-discovery-dir" 
                        class="input" 
                        value="${settings.discovery_dir || ""}"
                        readonly
                    >
                </div>

                <div class="input-group">
                    <label class="input-label">Rough Directory</label>
                    <input 
                        type="text" 
                        id="setting-rough-dir" 
                        class="input" 
                        value="${settings.rough_dir || ""}"
                        readonly
                    >
                </div>
            </div>

            <!-- Danger Zone -->
            <div class="card" style="border-color: var(--ctp-red);">
                <div class="card-header">
                    <h3 class="card-title" style="color: var(--ctp-red);">
                        <i data-lucide="alert-triangle"></i>
                        Danger Zone
                    </h3>
                </div>

                <p style="color: var(--ctp-subtext0); margin-bottom: 16px;">
                    These actions cannot be undone. Use with caution.
                </p>

                <div style="display: flex; gap: 12px; flex-wrap: wrap;">
                    <button class="btn btn-danger" id="btn-clear-deleted">
                        <i data-lucide="trash-2"></i>
                        Clear All Deleted Tracks
                    </button>
                    <button class="btn btn-danger" id="btn-reset-database">
                        <i data-lucide="rotate-ccw"></i>
                        Reset Database
                    </button>
                </div>
            </div>
        `;

    this.attachEventListeners();
  }

  attachEventListeners() {
    document
      .getElementById("btn-save-general")
      ?.addEventListener("click", async () => {
        const settings = {
          discovery_limit: parseInt(
            document.getElementById("setting-discovery-limit").value
          ),
          keep_threshold: parseInt(
            document.getElementById("setting-keep-threshold").value
          ),
        };

        try {
          await api.updateSettings(settings);
          alert(
            "Settings saved! (Note: Settings persistence not fully implemented yet)"
          );
        } catch (error) {
          alert("Failed to save settings");
        }
      });

    document
      .getElementById("btn-test-lastfm")
      ?.addEventListener("click", () => {
        alert("Last.fm connection test coming soon!");
      });

    document
      .getElementById("btn-test-navidrome")
      ?.addEventListener("click", () => {
        alert("Navidrome connection test coming soon!");
      });

    document
      .getElementById("btn-clear-deleted")
      ?.addEventListener("click", () => {
        if (confirm("Permanently remove all deleted tracks from database?")) {
          alert("Clear deleted tracks feature coming soon!");
        }
      });

    document
      .getElementById("btn-reset-database")
      ?.addEventListener("click", () => {
        if (
          confirm(
            "⚠️ WARNING: This will delete ALL data from Navigator database. This cannot be undone. Are you absolutely sure?"
          )
        ) {
          if (confirm("Final confirmation: Reset entire database?")) {
            alert("Database reset feature coming soon!");
          }
        }
      });
  }

  async refresh() {
    const container = document.getElementById("content");
    await this.render(container);
    lucide.createIcons();
  }
}
