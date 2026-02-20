import os
import csv
import numpy as np
from datetime import datetime

MEMORY_DIR = "backend/storage/performance"
MEMORY_FILE = os.path.join(MEMORY_DIR, "trade_memory.csv")


class PerformanceMemory:
    def __init__(self, max_trades=500):
        self.max_trades = max_trades
        os.makedirs(MEMORY_DIR, exist_ok=True)

        if not os.path.exists(MEMORY_FILE):
            with open(MEMORY_FILE, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow([
                    "timestamp",
                    "symbol",
                    "direction",
                    "confidence",
                    "expected_move",
                    "risk",
                    "pnl",
                    "R"
                ])

    # -------------------------------------------------
    # RECORD A TRADE
    # -------------------------------------------------
    def record_trade(
        self,
        symbol,
        direction,
        confidence,
        expected_move,
        risk,
        pnl
    ):
        
        # ---- HARD SCALAR SANITIZATION ----
        confidence = float(np.asarray(confidence).ravel()[0])
        expected_move = float(np.asarray(expected_move).ravel()[0])
        risk = float(np.asarray(risk).ravel()[0])
        pnl = float(np.asarray(pnl).ravel()[0])

        R = pnl / risk if risk > 0 else 0.0
        R = float(R)

        with open(MEMORY_FILE, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                datetime.utcnow().isoformat(),
                symbol,
                direction,
                confidence,
                expected_move,
                risk,
                pnl,
                R
            ])

    # -------------------------------------------------
    # LOAD RECENT TRADES
    # -------------------------------------------------
    def load_recent(self):
        if not os.path.exists(MEMORY_FILE):
            return []

        with open(MEMORY_FILE, "r") as f:
            rows = list(csv.DictReader(f))

        return rows[-self.max_trades:]

    # -------------------------------------------------
    # EXPECTANCY METRICS
    # -------------------------------------------------
    def expectancy(self):
        trades = self.load_recent()
        if not trades:
            return {
                "expectancy": 0.0,
                "win_rate": 0.0,
                "avg_win": 0.0,
                "avg_loss": 0.0,
                "trades": 0
            }

        R_vals = np.array([float(t["R"]) for t in trades])
        wins = R_vals[R_vals > 0]
        losses = R_vals[R_vals < 0]

        expectancy = R_vals.mean()
        win_rate = len(wins) / len(R_vals)

        return {
            "expectancy": float(expectancy),
            "win_rate": float(win_rate),
            "avg_win": float(wins.mean()) if len(wins) else 0.0,
            "avg_loss": float(losses.mean()) if len(losses) else 0.0,
            "trades": len(R_vals)
        }
    def max_drawdown(self):
        trades = self.load_recent()
        if not trades:
            return 0.0

        equity = [1.0]
        for t in trades:
            equity.append(equity[-1] * (1 + float(t["R"])))

        peak = equity[0]
        max_dd = 0.0
        for e in equity:
            peak = max(peak, e)
            dd = (peak - e) / peak
            max_dd = max(max_dd, dd)

        return float(max_dd)

    # -------------------------------------------------
    # DAILY PnL TRACKING
    # -------------------------------------------------
    def daily_pnl(self, date=None, symbol=None):
        trades = self.load_recent()
        if not trades:
            return 0.0

        if date is None:
            date = datetime.utcnow().date()

        pnl = 0.0
        for t in trades:
            ts = datetime.fromisoformat(t["timestamp"])
            if ts.date() == date:
                if symbol is None or t["symbol"] == symbol:
                    pnl += float(t["pnl"])

        return float(pnl)
