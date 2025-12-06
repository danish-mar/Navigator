import { api } from "./api.js";

export class DashboardPage {
  async render(container) {
    const [stats, activity] = await Promise.all([
      api.getStats(),
      api.getRecentActivity(),
    ]);

    container.innerHTML = `
            <div class="page-header">
                <h1 class="page-title">Dashboard</h1>
                <p class="page-subtitle">Welcome back! Here's what's happening with your music.</p>
            </div>

            <!-- Stats Cards -->
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-label">
                        <i data-lucide="library"></i>
                        Total Library
                    </div>
                    <div class="stat-value">${stats.total}</div>
                    <div class="stat-subtitle">tracks tracked</div>
                </div>

                <div class="stat-card">
                    <div class="stat-label">
                        <i data-lucide="clock"></i>
                        Pending Review
                    </div>
                    <div class="stat-value">${stats.pending}</div>
                    <div class="stat-subtitle">awaiting cleanup</div>
                </div>

                <div class="stat-card">
                    <div class="stat-label">
                        <i data-lucide="check-circle"></i>
                        Kept
                    </div>
                    <div class="stat-value">${stats.kept}</div>
                    <div class="stat-subtitle">in collection</div>
                </div>

                <div class="stat-card">
                    <div class="stat-label">
                        <i data-lucide="trash-2"></i>
                        Deleted
                    </div>
                    <div class="stat-value">${stats.deleted}</div>
                    <div class="stat-subtitle">removed tracks</div>
                </div>
            </div>

            <!-- Keep Rate -->
            <div class="card">
                <div class="card-header">
                    <h3 class="card-title">
                        <i data-lucide="trending-up"></i>
                        Discovery Success
                    </h3>
                </div>
                <div style="text-align: center; padding: 20px;">
                    <div style="font-size: 48px; font-weight: 700; color: var(--ctp-green);">
                        ${stats.keep_rate.toFixed(1)}%
                    </div>
                    <div style="color: var(--ctp-subtext0); margin-top: 8px;">
                        Keep rate across all discoveries
                    </div>
                </div>
            </div>

            <!-- Recent Activity -->
            <div class="card">
                <div class="card-header">
                    <h3 class="card-title">
                        <i data-lucide="activity"></i>
                        Recent Activity
                    </h3>
                </div>
                <div class="activity-timeline">
                    ${
                      activity.length > 0
                        ? activity
                            .map(
                              (item) => `
                        <div class="activity-item">
                            <div class="activity-icon">${item.icon}</div>
                            <div class="activity-content">
                                <div class="activity-message">${
                                  item.message
                                }</div>
                                <div class="activity-time">${this.formatTime(
                                  item.timestamp
                                )}</div>
                            </div>
                        </div>
                    `
                            )
                            .join("")
                        : '<p style="color: var(--ctp-overlay1); text-align: center; padding: 40px;">No recent activity</p>'
                    }
                </div>
            </div>

            <!-- Quick Actions -->
            <div class="card">
                <div class="card-header">
                    <h3 class="card-title">
                        <i data-lucide="zap"></i>
                        Quick Actions
                    </h3>
                </div>
                <div style="display: flex; gap: 12px; flex-wrap: wrap;">
                    <button class="btn btn-primary" onclick="window.location.hash='/discover'">
                        <i data-lucide="search"></i>
                        Discover Music
                    </button>
                    <button class="btn btn-secondary" onclick="window.location.hash='/library'">
                        <i data-lucide="library"></i>
                        Browse Library
                    </button>
                    <button class="btn btn-secondary" onclick="window.location.hash='/analytics'">
                        <i data-lucide="bar-chart-2"></i>
                        View Analytics
                    </button>
                </div>
            </div>
        `;

    this.addStyles();
  }

  addStyles() {
    if (!document.getElementById("dashboard-styles")) {
      const style = document.createElement("style");
      style.id = "dashboard-styles";
      style.textContent = `
                .activity-timeline {
                    display: flex;
                    flex-direction: column;
                    gap: 16px;
                }
                .activity-item {
                    display: flex;
                    gap: 16px;
                    align-items: flex-start;
                }
                .activity-icon {
                    font-size: 24px;
                    width: 40px;
                    height: 40px;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    background: var(--ctp-surface0);
                    border-radius: 8px;
                }
                .activity-content {
                    flex: 1;
                }
                .activity-message {
                    color: var(--ctp-text);
                    font-size: 14px;
                }
                .activity-time {
                    color: var(--ctp-overlay1);
                    font-size: 12px;
                    margin-top: 4px;
                }
            `;
      document.head.appendChild(style);
    }
  }

  formatTime(timestamp) {
    const date = new Date(timestamp);
    const now = new Date();
    const diff = Math.floor((now - date) / 1000); // seconds

    if (diff < 60) return "Just now";
    if (diff < 3600) return `${Math.floor(diff / 60)} minutes ago`;
    if (diff < 86400) return `${Math.floor(diff / 3600)} hours ago`;
    return `${Math.floor(diff / 86400)} days ago`;
  }

  async refresh() {
    const container = document.getElementById("content");
    await this.render(container);
    lucide.createIcons();
  }
}
