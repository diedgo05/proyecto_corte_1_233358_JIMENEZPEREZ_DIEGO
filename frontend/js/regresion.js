// regresion.js

async function loadRegModels() {
  try {
    const data = await API.metrics();
    const reg = data.regression;
    const container = document.getElementById("reg-models");
    let html = "";
    for (const [name, metrics] of Object.entries(reg.models)) {
      const isWinner = name === reg.best_model;
      html += `
        <div class="model-card ${isWinner ? "winner" : ""}">
          <div class="model-name">
            ${isWinner ? "🏆 " : ""}${name}
            ${isWinner ? '<span class="badge badge-success" style="font-size:.65rem">Ganador</span>' : ""}
          </div>
          <div class="model-metric"><span>CV R²</span><span class="val">${metrics.cv_r2}</span></div>
          <div class="model-metric"><span>Test RMSE</span><span class="val">$${metrics.test_rmse.toLocaleString()}</span></div>
          <div class="model-metric"><span>Test MAE</span><span class="val">$${metrics.test_mae.toLocaleString()}</span></div>
          <div class="model-metric"><span>Test R²</span><span class="val">${metrics.test_r2}</span></div>
        </div>`;
    }
    container.innerHTML = html;
  } catch (e) {
    console.error(e);
  }
}

async function predictCharges() {
  const btn = document.getElementById("btn-reg");
  btn.disabled = true;
  btn.textContent = "Calculando...";

  const body = {
    gender:          document.getElementById("r-gender").value,
    SeniorCitizen:   document.getElementById("r-senior").value,
    Partner:         document.getElementById("r-partner").value,
    Dependents:      document.getElementById("r-dependents").value,
    tenure:          parseInt(document.getElementById("r-tenure").value),
    PhoneService:    "Yes",
    MultipleLines:   "No",
    InternetService: document.getElementById("r-internet").value,
    OnlineSecurity:  "No",
    OnlineBackup:    "No",
    DeviceProtection:"No",
    TechSupport:     "No",
    StreamingTV:     "No",
    StreamingMovies: "No",
    Contract:        document.getElementById("r-contract").value,
    PaperlessBilling:document.getElementById("r-paperless").value,
    PaymentMethod:   document.getElementById("r-payment").value,
    MonthlyCharges:  parseFloat(document.getElementById("r-monthly").value),
    Churn:           "No",
  };

  try {
    const result = await API.predictCharges(body);
    const box = document.getElementById("reg-result");
    const predicted = result.predicted_total_charges;
    const range = result.target_range;
    const pct = Math.min(100, Math.round((predicted / range[1]) * 100));

    box.className = "result-box show";
    box.style.borderColor = "var(--primary)";
    box.style.background = "rgba(108,99,255,0.07)";
    box.innerHTML = `
      <div class="result-title" style="color:var(--primary)">
        💰 TotalCharges estimado: $${predicted.toLocaleString()}
      </div>
      <div class="result-prob">
        Modelo: ${result.model_used} &nbsp;·&nbsp;
        Rango en dataset: $${range[0].toLocaleString()} – $${range[1].toLocaleString()}
      </div>
      <div class="prob-bar" style="margin-top:12px">
        <div class="prob-fill low" style="width:${pct}%;background:var(--primary)"></div>
      </div>
      <p style="font-size:.78rem;color:var(--text-muted);margin-top:8px">
        Este cliente con ${body.tenure} meses de permanencia y $${body.MonthlyCharges}/mes 
        habría acumulado aproximadamente <strong>$${predicted.toLocaleString()}</strong> en cargos totales.
      </p>`;
  } catch (e) {
    alert("Error: " + e.message);
  }

  btn.disabled = false;
  btn.textContent = "Estimar TotalCharges";
}

document.addEventListener("DOMContentLoaded", () => {
  loadRegModels();
  document.getElementById("btn-reg").addEventListener("click", predictCharges);
});
