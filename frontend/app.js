// ===============================
// WEBSOCKET CONNECTION
// ===============================
const ws = new WebSocket("ws://localhost:8000/ws/live");

const statusDiv = document.getElementById("status");
const rows = document.getElementById("rows");

// Keep latest state per symbol
const state = {};

// -------------------------------
// CONNECTION EVENTS
// -------------------------------
ws.onopen = () => {
  statusDiv.textContent = "🟢 Connected to live engine";
};

ws.onerror = () => {
  statusDiv.textContent = "🔴 WebSocket error";
};

ws.onclose = () => {
  statusDiv.textContent = "🟠 Disconnected";
};

// -------------------------------
// LIVE DATA HANDLER
// -------------------------------
ws.onmessage = (event) => {
  const msg = JSON.parse(event.data);
  console.log("LIVE:", msg);

  /*
    Expected msg format from backend.broadcast():
    {
      symbol: "BTC/USDT",
      action: "BUY | SELL | HOLD | IGNORE",
      prediction: {
        confidence,
        regime,
        expected_move,
        prob_up,
        anomaly,
        network_score
      }
    }
  */

  state[msg.symbol] = msg;
  render();
};

// ===============================
// RENDER TABLE
// ===============================
function render() {
  rows.innerHTML = "";

  Object.values(state).forEach(item => {
    const p = item.prediction || {};

    const tr = document.createElement("tr");

    tr.innerHTML = `
      <td>${item.symbol}</td>
      <td>${item.action}</td>
      <td>${(p.confidence ?? 0).toFixed(3)}</td>
      <td>${p.regime ?? "-"}</td>
      <td>${(p.expected_move ?? 0).toFixed(5)}</td>
    `;

    // Color by action
    if (item.action === "BUY") tr.style.color = "#00ff00";
    if (item.action === "SELL") tr.style.color = "#ff4444";
    if (item.action === "IGNORE") tr.style.color = "#aaaaaa";

    rows.appendChild(tr);
  });
}
