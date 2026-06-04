// dashboard.js

async function loadDashboard() {
  try {
    const data = await API.olapSummary();
    const s = data.summary;

    document.getElementById("total-clientes").textContent = s.total_clientes.toLocaleString();
    document.getElementById("total-churn").textContent = s.total_churn.toLocaleString();
    document.getElementById("churn-rate").textContent = s.churn_rate_pct + "%";
    document.getElementById("avg-monthly").textContent = "$" + s.avg_monthly.toLocaleString();
    document.getElementById("total-revenue").textContent = "$" + Number(s.total_revenue).toLocaleString();
    document.getElementById("avg-tenure").textContent = s.avg_tenure + " meses";

    renderChurnByContract(data.churn_by_contract);
    renderChurnByInternet(data.churn_by_internet);
  } catch (e) {
    document.getElementById("dash-error").textContent = "No se pudo conectar al backend. Asegúrate de que el servidor esté corriendo en localhost:8000";
    document.getElementById("dash-error").style.display = "block";
  }
}

function renderChurnByContract(data) {
  const ctx = document.getElementById("chart-contract").getContext("2d");
  new Chart(ctx, {
    type: "bar",
    data: {
      labels: data.map(d => d.contract_type),
      datasets: [{
        label: "Churn Rate (%)",
        data: data.map(d => d.churn_rate),
        backgroundColor: ["#e63946", "#f3a712", "#2ec4b6"],
        borderRadius: 6,
      }]
    },
    options: {
      responsive: true,
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: ctx => ctx.parsed.y + "%" } }
      },
      scales: {
        x: { ticks: { color: "#8a8a9a" }, grid: { color: "rgba(255,255,255,0.05)" } },
        y: { ticks: { color: "#8a8a9a", callback: v => v + "%" }, grid: { color: "rgba(255,255,255,0.05)" }, beginAtZero: true }
      }
    }
  });
}

function renderChurnByInternet(data) {
  const ctx = document.getElementById("chart-internet").getContext("2d");
  new Chart(ctx, {
    type: "doughnut",
    data: {
      labels: data.map(d => d.internet_service),
      datasets: [{
        data: data.map(d => d.n),
        backgroundColor: ["#6c63ff", "#f72585", "#2ec4b6"],
        borderWidth: 0,
        hoverOffset: 8
      }]
    },
    options: {
      responsive: true,
      plugins: {
        legend: { labels: { color: "#e0e0e0", padding: 16 } },
        tooltip: {
          callbacks: {
            label: ctx => {
              const d2 = data[ctx.dataIndex];
              return ` ${d2.internet_service}: ${d2.n} clientes (churn ${d2.churn_rate}%)`;
            }
          }
        }
      }
    }
  });
}

document.addEventListener("DOMContentLoaded", loadDashboard);
