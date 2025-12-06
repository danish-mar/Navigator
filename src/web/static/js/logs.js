import { api } from "./api.js";

export class LogsPage {
  constructor() {
    this.autoRefresh = true;
    this.refreshInterval = null;
  }

  async render(container) {
    const logs = await api.getLogs(100);

    container.innerHTML = `
            <div class="page-header">
                <h1 class="page-title">System Logs</h1>
                <p class="page-subtitle">Monitor Navigator activity</p>
            </div>

            <!-- Log Controls -->
            <div class="card">
                <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;">
                    <div style="display: flex; gap: 8px;">
                        <button class="btn btn-secondary" data-level="all">All</button>
                        <button class="btn btn-secondary" data-level="info">Info</button>
                        <button class="btn btn-secondary" data-level="warning">Warnings</button>
                        <button class="btn btn-secondary" data-level="error">Errors</button>
                    </div>

                    <div style="display: flex; gap: 8px; align-items: center;">
                        <label style="display: flex; align-items: center; gap: 8px; font-size: 14px;">
                            <input type="checkbox" id="auto-refresh" ${
                              this.autoRefresh ? "checked" : ""
                            }>
                            Auto-refresh
                        </label>
                        <button class="btn btn-secondary" id="btn-refresh-logs">
                            <i data-lucide="refresh-cw"></i>
                            Refresh
                        </button>
                        <button class="btn btn-secondary" id="btn-clear-logs">
                            <i data-lucide="trash-2"></i>
                            Clear
                        </button>
                    </div>
                </div>
            </div>

            <!-- Logs Display -->
            <div class="card">
                <div id="logs-container" style="font-family: 'Monaco', 'Menlo', monospace; font-size: 13px;">
                    ${this.renderLogs(logs.logs)}
                </div>
            </div>
        `;

    this.attachEventListeners();
    this.startAutoRefresh();
  }

  renderLogs(logs) {
    if (!logs || logs.length === 0) {
      return '<p style="color: var(--ctp-overlay1); text-align: center; padding: 40px;">No logs available</p>';
    }

    return logs
      .map((log) => {
        const levelColors = {
          INFO: "var(--ctp-blue)",
          WARN: "var(--ctp-yellow)",
          WARNING: "var(--ctp-yellow)",
          ERROR: "var(--ctp-red)",
        };

        const color = levelColors[log.level] || "var(--ctp-text)";
        const time = new Date(log.timestamp).toLocaleTimeString();

        return `
                <div style="padding: 8px 12px; border-bottom: 1px solid var(--ctp-surface0); display: flex; gap: 16px;">
                    <span style="color: var(--ctp-overlay1); min-width: 80px;">${time}</span>
                    <span style="color: ${color}; font-weight: 600; min-width: 60px;">${log.level}</span>
                    <span style="color: var(--ctp-text); flex: 1;">${log.message}</span>
                </div>
            `;
      })
      .join("");
  }

  attachEventListeners() {
    document.getElementById("auto-refresh")?.addEventListener("change", (e) => {
      this.autoRefresh = e.target.checked;
      if (this.autoRefresh) {
        this.startAutoRefresh();
      } else {
        this.stopAutoRefresh();
      }
    });

    document
      .getElementById("btn-refresh-logs")
      ?.addEventListener("click", () => {
        this.refresh();
      });

    document.getElementById("btn-clear-logs")?.addEventListener("click", () => {
      if (confirm("Clear all logs?")) {
        document.getElementById("logs-container").innerHTML =
          '<p style="color: var(--ctp-overlay1); text-align: center; padding: 40px;">Logs cleared</p>';
      }
    });
  }

  startAutoRefresh() {
    if (this.refreshInterval) return;

    this.refreshInterval = setInterval(async () => {
      if (this.autoRefresh) {
        const logs = await api.getLogs(100);
        const container = document.getElementById("logs-container");
        if (container) {
          container.innerHTML = this.renderLogs(logs.logs);
        }
      }
    }, 5000); // Refresh every 5 seconds
  }

  stopAutoRefresh() {
    if (this.refreshInterval) {
      clearInterval(this.refreshInterval);
      this.refreshInterval = null;
    }
  }

  async refresh() {
    const container = document.getElementById("content");
    this.stopAutoRefresh();
    await this.render(container);
    lucide.createIcons();
  }
}
