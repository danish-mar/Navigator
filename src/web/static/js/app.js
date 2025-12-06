import { api } from "./api.js";
import { DashboardPage } from "./dashboard.js";
import { LibraryPage } from "./library.js";
import { DiscoverPage } from "./discover.js";
import { AnalyticsPage } from "./analytics.js";
import { SettingsPage } from "./settings.js";
import { LogsPage } from "./logs.js";

class Navigator {
  constructor() {
    this.currentPage = null;
    this.pages = {
      dashboard: new DashboardPage(),
      library: new LibraryPage(),
      discover: new DiscoverPage(),
      analytics: new AnalyticsPage(),
      settings: new SettingsPage(),
      logs: new LogsPage(),
    };

    this.init();
  }

  init() {
    // Setup navigation
    this.setupNavigation();

    // Setup quick actions
    this.setupQuickActions();

    // Setup WebSocket
    this.setupWebSocket();

    // Update status periodically
    this.updateStatus();
    setInterval(() => this.updateStatus(), 30000); // Every 30s

    // Handle initial route
    this.handleRoute();
    window.addEventListener("hashchange", () => this.handleRoute());

    // Sidebar toggle for mobile
    document.getElementById("sidebar-toggle")?.addEventListener("click", () => {
      document.getElementById("sidebar").classList.toggle("open");
    });

    // Initialize icons
    this.refreshIcons();
  }

  setupNavigation() {
    document.querySelectorAll(".nav-item").forEach((item) => {
      item.addEventListener("click", (e) => {
        e.preventDefault();
        const page = item.dataset.page;
        window.location.hash = `/${page === "dashboard" ? "" : page}`;

        // Close mobile sidebar
        document.getElementById("sidebar").classList.remove("open");
      });
    });
  }

  setupQuickActions() {
    document
      .getElementById("btn-discover-now")
      .addEventListener("click", async () => {
        try {
          this.showLoading(true);
          await api.runDiscovery();
          this.showToast(
            "Discovery started! Check logs for progress.",
            "success"
          );
        } catch (error) {
          this.showToast("Failed to start discovery", "error");
        } finally {
          this.showLoading(false);
        }
      });

    document
      .getElementById("btn-sync-now")
      .addEventListener("click", async () => {
        try {
          this.showLoading(true);
          await api.syncPlays();
          this.showToast("Syncing play counts...", "info");
          setTimeout(() => this.updateStatus(), 2000);
        } catch (error) {
          this.showToast("Failed to sync", "error");
        } finally {
          this.showLoading(false);
        }
      });

    document
      .getElementById("btn-cleanup-now")
      .addEventListener("click", async () => {
        if (confirm("Run cleanup for oldest pending week?")) {
          try {
            this.showLoading(true);
            // TODO: Get oldest week folder
            this.showToast("Cleanup feature coming soon", "info");
          } catch (error) {
            this.showToast("Failed to cleanup", "error");
          } finally {
            this.showLoading(false);
          }
        }
      });
  }

  setupWebSocket() {
    api.connectWebSocket((data) => {
      console.log("WebSocket message:", data);

      if (data.type === "discovery_started") {
        this.showToast("Discovery started", "info");
      } else if (data.type === "track_updated") {
        this.showToast("Track updated", "success");
        if (this.currentPage?.refresh) {
          this.currentPage.refresh();
        }
      } else if (data.type === "cleanup_complete") {
        this.showToast(`Cleanup complete: ${data.week}`, "success");
      }
    });
  }

  async updateStatus() {
    try {
      const [stats, status] = await Promise.all([
        api.getStats(),
        api.getStatus(),
      ]);

      // Update sidebar status
      document.getElementById("daemon-status").textContent =
        status.daemon_running ? "Running" : "Stopped";

      document.getElementById(
        "total-tracks"
      ).textContent = `${stats.total} tracks`;

      document.getElementById(
        "next-discovery"
      ).textContent = `Next: ${status.next_discovery}`;

      // Update header sync status
      const syncStatus = document.getElementById("sync-status");
      syncStatus.querySelector("span").textContent = "All synced";
    } catch (error) {
      console.error("Failed to update status:", error);
    }
  }

  handleRoute() {
    const hash = window.location.hash.slice(1) || "/";
    const pageName = hash === "/" ? "dashboard" : hash.slice(1);

    // Update active nav item
    document.querySelectorAll(".nav-item").forEach((item) => {
      item.classList.toggle("active", item.dataset.page === pageName);
    });

    // Load page
    this.loadPage(pageName);
  }

  async loadPage(pageName) {
    const page = this.pages[pageName];

    if (!page) {
      this.showToast("Page not found", "error");
      return;
    }

    this.currentPage = page;
    const content = document.getElementById("content");

    try {
      this.showLoading(true);
      await page.render(content);
      this.refreshIcons();
    } catch (error) {
      console.error(`Failed to load page ${pageName}:`, error);
      content.innerHTML = `
                <div class="card">
                    <h2>Error Loading Page</h2>
                    <p>${error.message}</p>
                </div>
            `;
    } finally {
      this.showLoading(false);
    }
  }

  showToast(message, type = "info") {
    const container = document.getElementById("toast-container");
    const toast = document.createElement("div");
    toast.className = `toast toast-${type}`;

    const icons = {
      success: "check-circle",
      error: "x-circle",
      warning: "alert-triangle",
      info: "info",
    };

    toast.innerHTML = `
            <i data-lucide="${icons[type] || "info"}"></i>
            <span>${message}</span>
        `;

    container.appendChild(toast);

    // Initialize icon
    lucide.createIcons({ nameAttr: "data-lucide" });

    // Auto remove after 5s
    setTimeout(() => {
      toast.style.animation = "slideIn 0.3s ease reverse";
      setTimeout(() => toast.remove(), 300);
    }, 5000);
  }

  showLoading(show) {
    document
      .getElementById("loading-overlay")
      .classList.toggle("hidden", !show);
  }

  refreshIcons() {
    // Re-initialize Lucide icons
    setTimeout(() => lucide.createIcons(), 100);
  }
}

// Initialize app when DOM is ready
if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", () => new Navigator());
} else {
  new Navigator();
}
