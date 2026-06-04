// api.js — wrapper centralizado para todos los fetch al backend

const API_BASE = "http://localhost:8000";

async function apiFetch(path, options = {}) {
  try {
    const res = await fetch(`${API_BASE}${path}`, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(err.detail || "Error en el servidor");
    }
    return await res.json();
  } catch (e) {
    console.error(`[API] ${path}:`, e.message);
    throw e;
  }
}

const API = {
  health:       ()       => apiFetch("/health"),
  metrics:      ()       => apiFetch("/metrics"),
  olapSummary:  ()       => apiFetch("/olap/summary"),
  olapRollup:   (level)  => apiFetch(`/olap/rollup?level=${level}`),
  olapDrilldown:(level, fi) => apiFetch(`/olap/drilldown?level=${level}${fi ? "&filter_internet="+encodeURIComponent(fi) : ""}`),
  olapSlice:    (senior) => apiFetch(`/olap/slice?senior=${senior}`),
  olapDice:     (contracts, internets) => {
    const qs = contracts.map(c => `contract_types=${encodeURIComponent(c)}`).join("&")
             + "&" + internets.map(i => `internet_services=${encodeURIComponent(i)}`).join("&");
    return apiFetch(`/olap/dice?${qs}`);
  },
  predictChurn:   (body) => apiFetch("/predict/classification", { method: "POST", body: JSON.stringify(body) }),
  predictCharges: (body) => apiFetch("/predict/regression",     { method: "POST", body: JSON.stringify(body) }),
};
