// clasificacion.js

async function loadModelComparison() {
  try {
    const data = await API.metrics();
    const clf = data.classification;
    const container = document.getElementById("clf-models");
    let html = "";
    for (const [name, metrics] of Object.entries(clf.models)) {
      const isWinner = name === clf.best_model;
      html += `
        <div class="model-card ${isWinner ? "winner" : ""}">
          <div class="model-name">
            ${isWinner ? "🏆 " : ""}${name}
            ${isWinner ? '<span class="badge badge-success" style="font-size:.65rem">Ganador</span>' : ""}
          </div>
          <div class="model-metric"><span>CV F1</span><span class="val">${metrics.cv_f1}</span></div>
          <div class="model-metric"><span>CV AUC</span><span class="val">${metrics.cv_auc}</span></div>
          <div class="model-metric"><span>Test AUC</span><span class="val">${metrics.test_auc}</span></div>
        </div>`;
    }
    container.innerHTML = html;
  } catch (e) {
    console.error(e);
  }
}

async function predictChurn() {
  const btn = document.getElementById("btn-predict");
  btn.disabled = true;
  btn.textContent = "Prediciendo...";

  const body = {
    gender:          document.getElementById("f-gender").value,
    SeniorCitizen:   document.getElementById("f-senior").value,
    Partner:         document.getElementById("f-partner").value,
    Dependents:      document.getElementById("f-dependents").value,
    tenure:          parseInt(document.getElementById("f-tenure").value),
    PhoneService:    document.getElementById("f-phone").value,
    MultipleLines:   document.getElementById("f-multilines").value,
    InternetService: document.getElementById("f-internet").value,
    OnlineSecurity:  document.getElementById("f-security").value,
    OnlineBackup:    document.getElementById("f-backup").value,
    DeviceProtection:document.getElementById("f-device").value,
    TechSupport:     document.getElementById("f-tech").value,
    StreamingTV:     document.getElementById("f-stv").value,
    StreamingMovies: document.getElementById("f-smovies").value,
    Contract:        document.getElementById("f-contract").value,
    PaperlessBilling:document.getElementById("f-paperless").value,
    PaymentMethod:   document.getElementById("f-payment").value,
    MonthlyCharges:  parseFloat(document.getElementById("f-monthly").value),
  };

  try {
    const result = await API.predictChurn(body);
    const box = document.getElementById("clf-result");
    const pct = Math.round(result.churn_probability * 100);
    const isChurn = result.churn_prediction === 1;

    box.className = "result-box show " + (isChurn ? "result-churn-yes" : "result-churn-no");
    box.innerHTML = `
      <div class="result-title" style="color:${isChurn ? "var(--danger)" : "var(--success)"}">
        ${isChurn ? "⚠️ Riesgo de Churn" : "✅ Cliente Estable"}
      </div>
      <div class="result-prob">Probabilidad de churn: <strong>${pct}%</strong> — Modelo: ${result.model_used}</div>
      <div class="prob-bar">
        <div class="prob-fill ${pct > 50 ? "high" : "low"}" style="width:${pct}%"></div>
      </div>
      <p style="font-size:.8rem;color:var(--text-muted);margin-top:8px">
        ${isChurn
          ? "Este cliente tiene alta probabilidad de cancelar. Considerar oferta de retención."
          : "Este cliente tiene baja probabilidad de cancelar en el corto plazo."}
      </p>`;
  } catch (e) {
    alert("Error al predecir: " + e.message);
  }

  btn.disabled = false;
  btn.textContent = "Predecir Churn";
}

document.addEventListener("DOMContentLoaded", () => {
  loadModelComparison();
  document.getElementById("btn-predict").addEventListener("click", predictChurn);
});
