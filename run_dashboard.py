import json
import asyncio
import threading
from integrated.integrated_trader import run_parallel
from backend.services.retrain_scheduler import start_retrainer


def start_retrainers():
    """
    Runs retrainers in background threads
    """
    start_retrainer("BTCUSDT", "5m", "crypto", interval_hours=24)
    start_retrainer("EURUSD", "5m", "forex", interval_hours=24)
    start_retrainer("NIFTY", "5m", "nse", interval_hours=24)


async def dashboard_loop(symbols, timeframe):
    """
    Main dashboard loop (24/7)
    """
    while True:
        try:
            await run_parallel(symbols, timeframe)
            await asyncio.sleep(5)  # prevent tight loop
        except Exception as e:
            print("[DASHBOARD ERROR]", e)
            await asyncio.sleep(5)


if __name__ == "__main__":
    # ---------------- LOAD CONFIG ----------------
    with open("config.json") as f:
        cfg = json.load(f)

    # ---------------- START RETRAINERS ----------------
    retrainer_thread = threading.Thread(
        target=start_retrainers,
        daemon=True
    )
    retrainer_thread.start()

    # ---------------- START DASHBOARD ----------------
    asyncio.run(
        dashboard_loop(
            cfg["symbols"],     # list of {symbol, type}
            cfg["timeframe"]
        )
    )
