const statsEl = document.getElementById("stats");
const alertsEl = document.getElementById("alerts");
const deviceSelectEl = document.getElementById("device-select");
const metricSelectEl = document.getElementById("metric-select");
const statusBadgeEl = document.getElementById("global-status-badge");
const statusTextEl = document.getElementById("global-status-text");

const chart = echarts.init(document.getElementById("chart"));

let selectedDeviceId = null;

function levelClass(level) {
  return (level || "GOOD").toLowerCase();
}

function renderStats(data) {
  const cards = [
    ["张力 (kN)", data.tension?.toFixed(2) ?? "--"],
    ["振动 RMS", data.vibration_rms?.toFixed(2) ?? "--"],
    ["倾角 (deg)", data.tilt_angle?.toFixed(2) ?? "--"],
    ["温度 (C)", data.temperature?.toFixed(1) ?? "--"],
    ["湿度 (%)", data.humidity?.toFixed(1) ?? "--"],
    ["电流 (A)", data.motor_current?.toFixed(2) ?? "--"],
    ["健康评分", data.health_score?.toFixed(0) ?? "--"],
    ["状态", data.health_level ?? "--"],
    ["时间", data.timestamp ? new Date(data.timestamp).toLocaleString() : "--"],
  ];

  statsEl.innerHTML = cards
    .map(
      ([label, value]) => `
        <div class="stat">
          <p class="stat-label">${label}</p>
          <p class="stat-value">${value}</p>
        </div>
      `,
    )
    .join("");
}

function renderAlerts(alerts) {
  if (!alerts.length) {
    alertsEl.innerHTML = '<p class="alert-message">暂时没有报警记录</p>';
    return;
  }

  alertsEl.innerHTML = alerts
    .map(
      (alert) => `
        <div class="alert-item ${levelClass(alert.level)}">
          <p class="alert-meta">${alert.device_id} · ${new Date(alert.timestamp).toLocaleString()} · ${alert.level}</p>
          <p class="alert-message">${alert.message}</p>
        </div>
      `,
    )
    .join("");
}

function updateGlobalStatus(latest) {
  const level = latest.health_level || "GOOD";
  statusBadgeEl.textContent = level;
  statusBadgeEl.className = `badge ${levelClass(level)}`;
  statusTextEl.textContent = latest.alerts?.[0] || "设备运行正常";
}

async function fetchJson(url) {
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json();
}

async function loadDevices() {
  const devices = await fetchJson("/api/devices");
  if (!devices.length) {
    deviceSelectEl.innerHTML = '<option value="">等待设备上报</option>';
    selectedDeviceId = null;
    return;
  }

  if (!selectedDeviceId || !devices.some((device) => device.device_id === selectedDeviceId)) {
    selectedDeviceId = devices[0].device_id;
  }

  deviceSelectEl.innerHTML = devices
    .map(
      (device) => `
        <option value="${device.device_id}" ${device.device_id === selectedDeviceId ? "selected" : ""}>
          ${device.device_name} (${device.health_level})
        </option>
      `,
    )
    .join("");
}

async function loadLatest() {
  if (!selectedDeviceId) {
    renderStats({});
    return;
  }
  const latest = await fetchJson(`/api/devices/${selectedDeviceId}/latest`);
  renderStats(latest);
  updateGlobalStatus(latest);
}

async function loadHistory() {
  if (!selectedDeviceId) {
    return;
  }
  const metric = metricSelectEl.value;
  const history = await fetchJson(`/api/devices/${selectedDeviceId}/history?metric=${metric}&limit=30`);
  chart.setOption({
    tooltip: {
      trigger: "axis",
    },
    grid: {
      left: 42,
      right: 20,
      top: 30,
      bottom: 40,
    },
    xAxis: {
      type: "category",
      data: history.map((item) => new Date(item.timestamp).toLocaleTimeString()),
    },
    yAxis: {
      type: "value",
    },
    series: [
      {
        type: "line",
        smooth: true,
        areaStyle: {},
        lineStyle: {
          width: 3,
        },
        data: history.map((item) => item.value),
      },
    ],
  });
}

async function loadAlerts() {
  const alerts = await fetchJson("/api/alerts?limit=12");
  renderAlerts(alerts);
}

async function refreshAll() {
  try {
    await loadDevices();
    await Promise.all([loadLatest(), loadHistory(), loadAlerts()]);
  } catch (error) {
    statusTextEl.textContent = `加载失败: ${error.message}`;
  }
}

deviceSelectEl.addEventListener("change", () => {
  selectedDeviceId = deviceSelectEl.value;
  refreshAll();
});

metricSelectEl.addEventListener("change", () => {
  loadHistory();
});

refreshAll();
setInterval(refreshAll, 3000);
window.addEventListener("resize", () => chart.resize());

