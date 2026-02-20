// ===============================
// GLOBAL STATE
// ===============================
let replayIndex = 200;
let btcData = [];
let altData = [];

const slider = document.getElementById("replaySlider");

// ===============================
// CREATE CHARTS
// ===============================
const btcChart = LightweightCharts.createChart(
  document.getElementById("btc"),
  { layout: { backgroundColor: "#0b0f14", textColor: "#0f0" } }
);

const altChart = LightweightCharts.createChart(
  document.getElementById("alt"),
  { layout: { backgroundColor: "#0b0f14", textColor: "#0f0" } }
);

const btcSeries = btcChart.addCandlestickSeries();
const altSeries = altChart.addCandlestickSeries();

// ===============================
// LOAD DATA (REPLAY API)
// ===============================
Promise.all([
  fetch("/replay/BTC/USDT").then(r => r.json()),
  fetch("/replay/ETH/USDT").then(r => r.json())
]).then(([btc, alt]) => {
  btcData = btc;
  altData = alt;

  slider.max = btc.length;
  draw();
});

// ===============================
// REPLAY CONTROL
// ===============================
slider.oninput = e => {
  replayIndex = parseInt(e.target.value);
  draw();
};

// ===============================
// DRAW FUNCTION
// ===============================
function draw() {

  // BTC is MASTER timeline
  const btcSlice = btcData.slice(0, replayIndex);
  const altSlice = altData.slice(0, replayIndex);

  // Candles
  btcSeries.setData(formatCandles(btcSlice));
  altSeries.setData(formatCandles(altSlice));

  // Overlays
  applyAttentionGlow(btcSeries, btcSlice);
  applyAttentionGlow(altSeries, altSlice);

  drawSMCZones(btcSeries, btcSlice);
  drawSMCZones(altSeries, altSlice);

  drawConfidenceCone(btcChart, btcSlice);
  drawConfidenceCone(altChart, altSlice);

  drawCapitalCurve(btcChart, btcSlice);

  drawStructureLabels(btcSeries, btcSlice);
  drawLiquiditySweeps(btcSeries, btcSlice);
  drawDisagreementHeatmap(btcChart, btcSlice);
  
  drawOrderBlocks(btcSeries, btcSlice);

  drawHTFAlignment(btcSlice);

  drawTradeReplay(btcChart, btcSlice);



  applyRegimeUI(btcSlice.at(-1)?.prediction?.regime);
}

// ===============================
// FORMAT OHLC
// ===============================
function formatCandles(data) {
  return data.map((d, i) => ({
    time: i,
    open: d.open,
    high: d.high,
    low: d.low,
    close: d.close
  }));
}

// ===============================
// ATTENTION HEATMAP (BODY GLOW)
// ===============================
function applyAttentionGlow(series, data) {
  data.forEach((d, i) => {
    const attn = d.attention_rollout?.slice(-1)[0] || 0;
    if (attn > 0.05) {
      series.setMarkers([{
        time: i,
        position: "inBar",
        color: `rgba(255,0,0,${Math.min(attn, 1)})`,
        shape: "circle"
      }]);
    }
  });
}

// ===============================
// REGIME-BASED UI SWITCH
// ===============================
function applyRegimeUI(regime) {
  document.body.className = "";

  if (!regime) return;

  if (regime.includes("TREND")) document.body.classList.add("regime-TREND");
  if (regime.includes("RANGE")) document.body.classList.add("regime-RANGE");
  if (regime.includes("VOL")) document.body.classList.add("regime-VOLATILITY");
  if (regime.includes("LIQ")) document.body.classList.add("regime-LIQUIDITY");
}
function drawSMCZones(series, data) {
  const zones = [];

  for (let i = 2; i < data.length - 2; i++) {
    const prev = data[i - 1];
    const curr = data[i];
    const next = data[i + 1];

    // ---- ORDER BLOCK (simple logic) ----
    if (
      curr.close > curr.open &&
      prev.close < prev.open &&
      next.close > next.open
    ) {
      zones.push({
        time: i,
        price: curr.low,
        color: "rgba(0,255,0,0.25)"
      });
    }

    // ---- FAIR VALUE GAP ----
    if (data[i - 2].high < data[i].low) {
      zones.push({
        time: i,
        price: data[i - 2].high,
        color: "rgba(255,165,0,0.25)"
      });
    }
  }

  zones.forEach(z => {
    series.createPriceLine({
      price: z.price,
      color: z.color,
      lineWidth: 2,
      lineStyle: LightweightCharts.LineStyle.Dotted
    });
  });
}
function drawConfidenceCone(chart, data) {
  const upper = [];
  const lower = [];

  data.forEach((d, i) => {
    const pred = d.prediction || {};
    const close = d.close;

    const move = pred.expected_move || 0;
    const unc = pred.uncertainty || 0;

    upper.push({ time: i, value: close * (1 + move + unc) });
    lower.push({ time: i, value: close * (1 + move - unc) });
  });

  const upperSeries = chart.addLineSeries({
    color: "rgba(0,200,255,0.4)",
    lineWidth: 1
  });

  const lowerSeries = chart.addLineSeries({
    color: "rgba(0,200,255,0.4)",
    lineWidth: 1
  });

  upperSeries.setData(upper);
  lowerSeries.setData(lower);
}
function drawCapitalCurve(chart, data) {
  let capital = 100000; // starting capital
  const equity = [];

  data.forEach((d, i) => {
    const p = d.prediction || {};
    const conf = p.confidence || 0;
    const dir = (p.prob_up || 0) > (p.prob_down || 0) ? 1 : -1;

    const ret = (d.close - d.open) / d.open;
    capital += capital * ret * conf * dir * 0.05;

    equity.push({ time: i, value: capital });
  });

  const equitySeries = chart.addLineSeries({
    color: "lime",
    lineWidth: 2
  });

  equitySeries.setData(equity);
}
function drawStructureLabels(series, data) {
  const markers = [];

  for (let i = 2; i < data.length; i++) {
    const prev = data[i - 1];
    const curr = data[i];

    // BOS
    if (curr.high > prev.high && curr.close > prev.high) {
      markers.push({
        time: i,
        position: "aboveBar",
        color: "lime",
        shape: "arrowUp",
        text: "BOS"
      });
    }

    // CHoCH
    if (curr.low < prev.low && curr.close < prev.low) {
      markers.push({
        time: i,
        position: "belowBar",
        color: "red",
        shape: "arrowDown",
        text: "CHoCH"
      });
    }
  }

  series.setMarkers(markers);
}
function drawLiquiditySweeps(series, data) {
  const markers = [];

  for (let i = 1; i < data.length; i++) {
    const c = data[i];

    const upperWick = c.high - Math.max(c.open, c.close);
    const lowerWick = Math.min(c.open, c.close) - c.low;
    const body = Math.abs(c.close - c.open);

    // Buy-side liquidity grab
    if (upperWick > body * 2) {
      markers.push({
        time: i,
        position: "aboveBar",
        color: "orange",
        shape: "circle",
        text: "LIQ ↑"
      });
    }

    // Sell-side liquidity grab
    if (lowerWick > body * 2) {
      markers.push({
        time: i,
        position: "belowBar",
        color: "orange",
        shape: "circle",
        text: "LIQ ↓"
      });
    }
  }

  series.setMarkers(markers);
}
function drawDisagreementHeatmap(chart, data) {
  const heat = [];

  data.forEach((d, i) => {
    const e = d.prediction?.ensemble;
    if (!e) return;

    const values = Object.values(e);
    const mean = values.reduce((a, b) => a + b, 0) / values.length;
    const variance = values.reduce((a, b) => a + Math.abs(b - mean), 0);

    heat.push({
      time: i,
      value: variance
    });
  });

  const heatSeries = chart.addHistogramSeries({
    color: "rgba(255,0,0,0.4)",
    priceFormat: { type: "volume" },
    scaleMargins: { top: 0.8, bottom: 0 }
  });

  heatSeries.setData(heat);
}
function drawOrderBlocks(series, data) {
  const boxes = [];

  for (let i = 2; i < data.length; i++) {
    const prev = data[i - 1];
    const curr = data[i];

    // Bullish Order Block
    if (curr.close > curr.open && prev.close < prev.open) {
      boxes.push({
        from: i - 1,
        to: i + 10,
        top: prev.high,
        bottom: prev.low,
        color: "rgba(0,255,0,0.15)"
      });
    }

    // Bearish Order Block
    if (curr.close < curr.open && prev.close > prev.open) {
      boxes.push({
        from: i - 1,
        to: i + 10,
        top: prev.high,
        bottom: prev.low,
        color: "rgba(255,0,0,0.15)"
      });
    }
  }

  boxes.forEach(b => {
    series.createPriceLine({
      price: b.top,
      color: b.color,
      lineWidth: 1
    });
    series.createPriceLine({
      price: b.bottom,
      color: b.color,
      lineWidth: 1
    });
  });
}
function drawHTFAlignment(data) {
  const htf = data.at(-1)?.prediction?.htf_bias;
  const ltf = data.at(-1)?.prediction?.regime;

  if (!htf || !ltf) return;

  const aligned = htf.includes("UP") && ltf.includes("TREND");

  document.body.style.border =
    aligned ? "4px solid lime" : "4px solid red";
}
function drawTradeReplay(chart, data) {
  let position = null;
  let capital = 100000;
  const trades = [];

  data.forEach((d, i) => {
    const p = d.prediction || {};
    const action = d.action;

    if (action === "LONG" && !position) {
      position = { entry: d.close, index: i };
    }

    if (action === "SHORT" && !position) {
      position = { entry: d.close, index: i, short: true };
    }

    if (action === "EXIT" && position) {
      const pnl = position.short
        ? position.entry - d.close
        : d.close - position.entry;

      capital += pnl;
      trades.push({ time: i, value: capital });
      position = null;
    }
  });

  const tradeSeries = chart.addLineSeries({
    color: "yellow",
    lineWidth: 2
  });

  tradeSeries.setData(trades);
}
