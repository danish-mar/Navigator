// API Client Module
export class API {
  constructor(baseURL = "") {
    this.baseURL = baseURL;
    this.ws = null;
    this.listeners = new Map();
  }

  // Generic fetch wrapper
  async request(endpoint, options = {}) {
    try {
      const response = await fetch(`${this.baseURL}${endpoint}`, {
        ...options,
        headers: {
          "Content-Type": "application/json",
          ...options.headers,
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      return await response.json();
    } catch (error) {
      console.error(`API Error (${endpoint}):`, error);
      throw error;
    }
  }

  // GET request
  async get(endpoint) {
    return this.request(endpoint);
  }

  // POST request
  async post(endpoint, data = {}) {
    return this.request(endpoint, {
      method: "POST",
      body: JSON.stringify(data),
    });
  }

  // DELETE request
  async delete(endpoint) {
    return this.request(endpoint, { method: "DELETE" });
  }

  // --- Stats & Status ---
  async getStats() {
    return this.get("/api/stats");
  }

  async getStatus() {
    return this.get("/api/status");
  }

  async getRecentActivity() {
    return this.get("/api/activity/recent");
  }

  // --- Tracks ---
  async getTracks(params = {}) {
    const query = new URLSearchParams(params).toString();
    return this.get(`/api/tracks${query ? "?" + query : ""}`);
  }

  async getTrack(id) {
    return this.get(`/api/tracks/${id}`);
  }

  async toggleFavorite(id) {
    return this.post(`/api/tracks/${id}/favorite`);
  }

  async deleteTrack(id) {
    return this.delete(`/api/tracks/${id}`);
  }

  // --- Discovery ---
  async runDiscovery() {
    return this.post("/api/discover/run");
  }

  async downloadArtist(artist, limit = 10) {
    return this.post("/api/discover/artist", { artist, limit });
  }

  async downloadTrack(artist, track) {
    return this.post("/api/discover/track", { artist, track });
  }

  async searchArtists(query) {
    return this.get(
      `/api/discover/search/artist?query=${encodeURIComponent(query)}`
    );
  }

  async searchTracks(query) {
    return this.get(
      `/api/discover/search/track?query=${encodeURIComponent(query)}`
    );
  }

  // --- Sync ---
  async syncPlays() {
    return this.post("/api/sync/plays");
  }

  async syncLibrary() {
    return this.post("/api/sync/library");
  }

  async syncStarred() {
    return this.post("/api/sync/starred");
  }

  // --- Analytics ---
  async getGrowthData() {
    return this.get("/api/analytics/growth");
  }

  async getTopArtists() {
    return this.get("/api/analytics/artists");
  }

  async getWeeklyStats() {
    return this.get("/api/analytics/weekly");
  }

  // --- Settings ---
  async getSettings() {
    return this.get("/api/settings");
  }

  async updateSettings(settings) {
    return this.post("/api/settings", settings);
  }

  // --- Logs ---
  async getLogs(limit = 100) {
    return this.get(`/api/logs?limit=${limit}`);
  }

  // --- WebSocket ---
  connectWebSocket(onMessage) {
    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const wsURL = `${protocol}//${window.location.host}/ws`;

    this.ws = new WebSocket(wsURL);

    this.ws.onopen = () => {
      console.log("WebSocket connected");
    };

    this.ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (onMessage) onMessage(data);

      // Emit to listeners
      this.listeners.forEach((callback) => callback(data));
    };

    this.ws.onerror = (error) => {
      console.error("WebSocket error:", error);
    };

    this.ws.onclose = () => {
      console.log("WebSocket disconnected");
      // Reconnect after 5 seconds
      setTimeout(() => this.connectWebSocket(onMessage), 5000);
    };
  }

  onWebSocketMessage(callback) {
    const id = Math.random().toString(36);
    this.listeners.set(id, callback);
    return () => this.listeners.delete(id);
  }
}

// Export singleton instance
export const api = new API();
