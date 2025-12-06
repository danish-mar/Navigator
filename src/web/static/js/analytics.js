import { api } from "./api.js";

export class AnalyticsPage {
  constructor() {
    this.charts = {};
  }

  async render(container) {
    const [growthData, artistsData, weeklyData] = await Promise.all([
      api.getGrowthData(),
      api.getTopArtists(),
      api.getWeeklyStats(),
    ]);

    container.innerHTML = `
            <div class="page-header">
                <h1 class="page-title">Analytics</h1>
                <p class="page-subtitle">Insights into your music discovery</p>
            </div>

            <!-- Library Growth -->
            <div class="card">
                <div class="card-header">
                    <h3 class="card-title">
                        <i data-lucide="trending-up"></i>
                        Library Growth
                    </h3>
                </div>
                <canvas id="chart-growth"></canvas>
            </div>

            <!-- Weekly Performance -->
            <div class="card">
                <div class="card-header">
                    <h3 class="card-title">
                        <i data-lucide="bar-chart-2"></i>
                        Weekly Discovery Performance
                    </h3>
                </div>
                <canvas id="chart-weekly"></canvas>
            </div>

            <!-- Top Artists -->
            <div class="card">
                <div class="card-header">
                    <h3 class="card-title">
                        <i data-lucide="mic"></i>
                        Top Artists
                    </h3>
                </div>
                <div id="artists-list">
                    ${artistsData.artists
                      .map((artist, i) => {
                        const percentage =
                          (artist.count / artistsData.artists[0].count) * 100;
                        return `
                            <div style="margin-bottom: 16px;">
                                <div style="display: flex; justify-content: space-between; margin-bottom: 4px;">
                                    <span style="color: var(--ctp-text);">${
                                      i + 1
                                    }. ${artist.name}</span>
                                    <span style="color: var(--ctp-subtext0);">${
                                      artist.count
                                    } tracks</span>
                                </div>
                                <div style="height: 8px; background: var(--ctp-surface0); border-radius: 4px; overflow: hidden;">
                                    <div style="height: 100%; width: ${percentage}%; background: var(--ctp-blue); border-radius: 4px;"></div>
                                </div>
                            </div>
                        `;
                      })
                      .join("")}
                </div>
            </div>
        `;

    // Render charts
    this.renderGrowthChart(growthData);
    this.renderWeeklyChart(weeklyData);
  }

  renderGrowthChart(data) {
    const ctx = document.getElementById("chart-growth");

    if (this.charts.growth) {
      this.charts.growth.destroy();
    }

    this.charts.growth = new Chart(ctx, {
      type: "line",
      data: {
        labels: data.labels,
        datasets: [
          {
            label: "Total Tracks",
            data: data.data,
            borderColor: "#89b4fa",
            backgroundColor: "rgba(137, 180, 250, 0.1)",
            tension: 0.4,
            fill: true,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: true,
        plugins: {
          legend: {
            labels: {
              color: "#cdd6f4",
            },
          },
        },
        scales: {
          y: {
            beginAtZero: true,
            grid: {
              color: "#313244",
            },
            ticks: {
              color: "#a6adc8",
            },
          },
          x: {
            grid: {
              color: "#313244",
            },
            ticks: {
              color: "#a6adc8",
            },
          },
        },
      },
    });
  }

  renderWeeklyChart(data) {
    const ctx = document.getElementById("chart-weekly");

    if (this.charts.weekly) {
      this.charts.weekly.destroy();
    }

    this.charts.weekly = new Chart(ctx, {
      type: "bar",
      data: {
        labels: data.weeks.map((w) => w.week),
        datasets: [
          {
            label: "Discovered",
            data: data.weeks.map((w) => w.discovered),
            backgroundColor: "#89b4fa",
          },
          {
            label: "Kept",
            data: data.weeks.map((w) => w.kept),
            backgroundColor: "#a6e3a1",
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: true,
        plugins: {
          legend: {
            labels: {
              color: "#cdd6f4",
            },
          },
        },
        scales: {
          y: {
            beginAtZero: true,
            grid: {
              color: "#313244",
            },
            ticks: {
              color: "#a6adc8",
            },
          },
          x: {
            grid: {
              color: "#313244",
            },
            ticks: {
              color: "#a6adc8",
            },
          },
        },
      },
    });
  }

  async refresh() {
    const container = document.getElementById("content");
    await this.render(container);
    lucide.createIcons();
  }
}
