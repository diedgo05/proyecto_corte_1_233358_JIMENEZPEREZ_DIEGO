// olap.js

let olapChart = null;

function showLoading(containerId) {
  document.getElementById(containerId).innerHTML =
    '<div class="loading"><div class="spinner"></div> Consultando warehouse...</div>';
}

// ── ROLLUP ──────────────────────────────────────────────
async function loadRollup(level) {
  showLoading("rollup-result");
  const data = await API.olapRollup(level);
  let html = `<table class="data-table"><thead><tr>`;

  const keys = Object.keys(data[0] || {});
  keys.forEach(k => html += `<th>${k}</th>`);
  html += "</tr></thead><tbody>";

  data.forEach(row => {
    html += "<tr>";
    keys.forEach(k => {
      let val = row[k];
      if (k === "churn_rate_pct") {
        const cls = val > 40 ? "badge-danger" : val > 20 ? "badge-warning" : "badge-success";
        val = `<span class="badge ${cls}">${val}%</span>`;
      } else if (typeof val === "number" && k.includes("revenue")) {
        val = "$" + val.toLocaleString();
      }
      html += `<td>${val}</td>`;
    });
    html += "</tr>";
  });
  html += "</tbody></table>";
  document.getElementById("rollup-result").innerHTML = html;

  // Gráfica
  if (olapChart) olapChart.destroy();
  const ctx = document.getElementById("olap-chart").getContext("2d");
  olapChart = new Chart(ctx, {
    type: "bar",
    data: {
      labels: data.map(d => d.contract_type || d.tenure_group || d.nivel),
      datasets: [{
        label: "Churn Rate (%)",
        data: data.map(d => d.churn_rate_pct),
        backgroundColor: "#6c63ff",
        borderRadius: 6,
      }, {
        label: "Clientes",
        data: data.map(d => d.total_clientes),
        backgroundColor: "#f72585",
        borderRadius: 6,
        yAxisID: "y1"
      }]
    },
    options: {
      responsive: true,
      plugins: { legend: { labels: { color: "#e0e0e0" } } },
      scales: {
        x: { ticks: { color: "#8a8a9a" }, grid: { color: "rgba(255,255,255,0.05)" } },
        y: { ticks: { color: "#8a8a9a", callback: v => v + "%" }, grid: { color: "rgba(255,255,255,0.05)" }, beginAtZero: true, title: { display: true, text: "Churn %", color: "#8a8a9a" } },
        y1: { position: "right", ticks: { color: "#8a8a9a" }, grid: { display: false }, title: { display: true, text: "Clientes", color: "#8a8a9a" } }
      }
    }
  });
}

// ── DRILLDOWN ────────────────────────────────────────────
async function loadDrilldown(level, filterInternet) {
  showLoading("drilldown-result");
  const data = await API.olapDrilldown(level, filterInternet);
  let html = `<table class="data-table"><thead><tr>`;
  const keys = Object.keys(data[0] || {});
  keys.forEach(k => html += `<th>${k}</th>`);
  html += "</tr></thead><tbody>";
  data.forEach(row => {
    html += "<tr>";
    keys.forEach(k => {
      let val = row[k];
      if (k === "churn_rate_pct") {
        const cls = val > 40 ? "badge-danger" : val > 20 ? "badge-warning" : "badge-success";
        val = `<span class="badge ${cls}">${val}%</span>`;
      }
      html += `<td>${val}</td>`;
    });
    html += "</tr>";
  });
  html += "</tbody></table>";
  document.getElementById("drilldown-result").innerHTML = html;
}

// ── SLICE ─────────────────────────────────────────────────
async function loadSlice(senior) {
  showLoading("slice-result");
  const data = await API.olapSlice(senior);
  let html = `<p style="color:var(--text-muted);font-size:.82rem;margin-bottom:12px">
    Segmento fijado: <strong>SeniorCitizen = ${senior}</strong> — el cubo se redujo a contrato × internet</p>`;
  html += `<table class="data-table"><thead><tr>`;
  const keys = Object.keys(data[0] || {});
  keys.forEach(k => html += `<th>${k}</th>`);
  html += "</tr></thead><tbody>";
  data.slice(0, 15).forEach(row => {
    html += "<tr>";
    keys.forEach(k => {
      let val = row[k];
      if (k === "churn_rate_pct") {
        const cls = val > 40 ? "badge-danger" : val > 20 ? "badge-warning" : "badge-success";
        val = `<span class="badge ${cls}">${val}%</span>`;
      } else if (typeof val === "number") {
        val = typeof val === "number" && !Number.isInteger(val) ? "$" + val.toFixed(2) : val;
      }
      html += `<td>${val}</td>`;
    });
    html += "</tr>";
  });
  html += "</tbody></table>";
  document.getElementById("slice-result").innerHTML = html;
}

// ── DICE ──────────────────────────────────────────────────
async function loadDice() {
  const contracts = Array.from(document.querySelectorAll(".dice-contract:checked")).map(e => e.value);
  const internets = Array.from(document.querySelectorAll(".dice-internet:checked")).map(e => e.value);
  if (!contracts.length || !internets.length) {
    alert("Selecciona al menos un contrato y un tipo de internet");
    return;
  }
  showLoading("dice-result");
  const data = await API.olapDice(contracts, internets);
  if (!data.length) {
    document.getElementById("dice-result").innerHTML = '<p style="color:var(--text-muted);padding:20px">Sin resultados para esa combinación.</p>';
    return;
  }
  let html = `<table class="data-table"><thead><tr>`;
  const keys = Object.keys(data[0]);
  keys.forEach(k => html += `<th>${k}</th>`);
  html += "</tr></thead><tbody>";
  data.forEach(row => {
    html += "<tr>";
    keys.forEach(k => {
      let val = row[k];
      if (k === "churn_rate_pct") {
        const cls = val > 40 ? "badge-danger" : val > 20 ? "badge-warning" : "badge-success";
        val = `<span class="badge ${cls}">${val}%</span>`;
      } else if (k === "total_revenue") {
        val = "$" + Number(val).toLocaleString();
      }
      html += `<td>${val}</td>`;
    });
    html += "</tr>";
  });
  html += "</tbody></table>";
  document.getElementById("dice-result").innerHTML = html;
}

// ── TAB SWITCHING ─────────────────────────────────────────
function switchTab(tabName) {
  document.querySelectorAll(".olap-section").forEach(s => s.style.display = "none");
  document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
  document.getElementById("section-" + tabName).style.display = "block";
  document.querySelector(`[data-tab="${tabName}"]`).classList.add("active");
}

document.addEventListener("DOMContentLoaded", () => {
  // Rollup
  loadRollup("contract");
  document.querySelectorAll(".rollup-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".rollup-btn").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      loadRollup(btn.dataset.level);
    });
  });

  // Drilldown
  loadDrilldown("internet");
  document.getElementById("dd-level").addEventListener("change", e => {
    const fi = document.getElementById("dd-filter").value || null;
    loadDrilldown(e.target.value, fi);
  });
  document.getElementById("dd-filter").addEventListener("change", e => {
    const level = document.getElementById("dd-level").value;
    loadDrilldown(level, e.target.value || null);
  });

  // Slice
  loadSlice("Yes");
  document.getElementById("slice-senior").addEventListener("change", e => loadSlice(e.target.value));

  // Tabs
  document.querySelectorAll(".tab-btn").forEach(btn => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
  });

  switchTab("rollup");
});
