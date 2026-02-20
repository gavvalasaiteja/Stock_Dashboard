from fastapi import APIRouter
from backend.services.performance import metrics
from backend.services.replay_engine import replay
from backend.data.market_fetcher import MarketFetcher
from backend.services.market_graph import build_causality_graph

router = APIRouter()

@router.get("/health")
def health():
    return {"status": "running"}
# ------------------------
# PERFORMANCE METRICS
# ------------------------
@router.get("/metrics")
def get_metrics():
    return metrics()

# ------------------------
# REPLAY & EXPLAIN MODE
# ------------------------
@router.get("/replay/{symbol}")
def replay_view(symbol: str):
    fetcher = MarketFetcher()

    # Auto-detect market type by symbol
    market_type = "crypto" if "/" in symbol else "stock"

    df = fetcher.get_ohlcv(symbol, "5m", market_type=market_type)
    model_path = f"backend/storage/models/{symbol}.joblib"

    return replay(symbol, df, model_path).to_dict()

# ------------------------
# CROSS-MARKET CAUSALITY
# ------------------------
@router.get("/causality")
def causality():
    fetcher = MarketFetcher()

    markets = {
        "BTC": fetcher.get_ohlcv("BTC/USDT", "5m", market_type="crypto"),
        "EURUSD": fetcher.get_ohlcv("EURUSD=X", "5m", market_type="forex"),
        "AAPL": fetcher.get_ohlcv("AAPL", "5m", market_type="stock"),
    }

    return build_causality_graph(markets)

@router.get("/causality_graph")
def causality_graph():
    fetcher = MarketFetcher()

    markets = {
        "BTC": fetcher.get_ohlcv("BTC/USDT", "5m", market_type="crypto"),
        "EURUSD": fetcher.get_ohlcv("EURUSD=X", "5m", market_type="forex"),
        "AAPL": fetcher.get_ohlcv("AAPL", "5m", market_type="stock")
    }

    graph = build_causality_graph(markets)

    nodes = list(markets.keys())
    edges = [
        {"source": k.split(" → ")[0], "target": k.split(" → ")[1], "weight": v}
        for k, v in graph.items() if v > 0.1
    ]

    return {"nodes": nodes, "edges": edges}

@router.get("/policy_timeline")
def policy_timeline():
    import pandas as pd
    df = pd.read_csv("policy_log.csv", names=["time","aggression"])
    return df.to_dict()
