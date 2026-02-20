import pandas as pd
import numpy as np

try:
    import ccxt
except ImportError:
    ccxt = None

try:
    import yfinance as yf
except ImportError:
    yf = None


class MarketFetcher:
    """
    Unified Market Fetcher
    Supported modes:
    shadow | crypto | forex | nse | stock
    """

    def __init__(self, mode="shadow"):
        self.mode = mode
        self.exchange = None
        if mode == "crypto" and ccxt:
            self.exchange = ccxt.binance()

    def get_ohlcv(
        self,
        symbol: str,
        timeframe: str,
        limit: int = 200,
        market_type: str | None = None
    ):
        mode = market_type if market_type else self.mode

        if mode == "shadow":
            return self._shadow_data(limit)

        if mode == "crypto":
            return self._crypto_data(symbol, timeframe, limit)

        if mode == "forex":
            return self._forex_data(symbol, timeframe, limit)

        if mode in ("nse", "stock"):
            return self._nse_data(symbol, timeframe, limit)

        raise ValueError(f"Invalid market mode: {mode}")

    # ---------------- SHADOW ----------------
    def _shadow_data(self, limit):
        np.random.seed(42)
        price = np.cumsum(np.random.randn(limit)) + 100
        return pd.DataFrame({
            "open": price + np.random.randn(limit) * 0.2,
            "high": price + np.random.rand(limit),
            "low": price - np.random.rand(limit),
            "close": price + np.random.randn(limit) * 0.2,
            "volume": np.random.randint(100, 1000, limit)
        })

    # ---------------- CRYPTO ----------------
    def _crypto_data(self, symbol, timeframe, limit):
        if not ccxt:
            raise ImportError("ccxt not installed")
        if not self.exchange:
            self.exchange = ccxt.binance()

        data = self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
        df = pd.DataFrame(
            data, columns=["time", "open", "high", "low", "close", "volume"]
        )
        return df[["open", "high", "low", "close", "volume"]]

    # ---------------- FOREX ----------------
    def _forex_data(self, symbol, timeframe, limit):
        if not yf:
            raise ImportError("yfinance not installed")

        tf_map = {
            "1m": "1m", "5m": "5m", "15m": "15m",
            "30m": "30m", "1h": "60m", "1d": "1d"
        }

        interval = tf_map.get(timeframe, "5m")

        df = yf.download(
            symbol,
            period="60d",
            interval=interval,
            progress=False
        )
        if df is None or df.empty:
            print(f"[WARN] Forex fetch failed for {symbol}, using shadow data")
            return self._shadow_data(limit)


        return df.tail(limit).rename(columns=str.lower)[
            ["open", "high", "low", "close", "volume"]
        ]

    # ---------------- NSE / STOCK ----------------
    def _nse_data(self, symbol, timeframe, limit):
        if not yf:
            raise ImportError("yfinance not installed")

        tf_map = {
            "1m": "1m", "5m": "5m", "15m": "15m",
            "30m": "30m", "1h": "60m", "1d": "1d"
        }

        interval = tf_map.get(timeframe, "5m")

        yahoo_symbol = symbol if symbol.startswith("^") else symbol + ".NS"

        df = yf.download(
            yahoo_symbol,
            period="60d",
            interval=interval,
            progress=False
        )

        if df is None or df.empty:
            print(f"[WARN] NSE fetch failed for {symbol}, using shadow data")
            return self._shadow_data(limit)

        return df.tail(limit).rename(columns=str.lower)[
            ["open", "high", "low", "close", "volume"]
        ]
