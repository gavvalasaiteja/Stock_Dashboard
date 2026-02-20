import time
import threading
from backend.data.market_fetcher import MarketFetcher
from backend.ml.feature_engineering import build_market_state
from backend.ml.trainer import Trainer

class RetrainerScheduler:
    def __init__(self, symbol, timeframe, market_type, interval_hours=24):
        self.symbol = symbol
        self.timeframe = timeframe
        self.market_type = market_type
        self.interval = interval_hours * 3600
        self.fetcher = MarketFetcher(mode=market_type)
        self.trainer = Trainer()
        self.running = True

    def run(self):
        while self.running:
            try:
                df = self.fetcher.get_ohlcv(
                    self.symbol,
                    self.timeframe,
                    market_type=self.market_type
                )

                states = [
                    build_market_state(df.iloc[:i])["vector"]
                    for i in range(50, len(df))
                ]

                if len(states) < 400:
                    self.trainer.train_and_save(self.symbol, states)
                    print(f"[RETRAIN OK] {self.symbol}")
                time.sleep(self.interval)

            except Exception as e:
                print(f"[RETRAIN ERROR] {self.symbol}: {e}")

            time.sleep(self.interval)

    def stop(self):
        self.running = False


def start_retrainer(symbol, timeframe, market_type, interval_hours=24):
    t = threading.Thread(
        target=RetrainerScheduler(
            symbol, timeframe, market_type, interval_hours
        ).run,
        daemon=True
    )
    t.start()
