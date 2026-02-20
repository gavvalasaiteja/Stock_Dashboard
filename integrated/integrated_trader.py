import os
import asyncio
import torch

import numpy as np
from datetime import datetime


from backend.data.market_fetcher import MarketFetcher
from backend.ml.feature_engineering import build_market_state
from backend.ml.trainer import Trainer
from backend.ml.predictor import Predictor
from backend.services.signal_engine import decide
from backend.logger import log_event
from backend.api.server import broadcast

from backend.ml.rl_policy import RLPolicy
from backend.services.hedge_engine import suggest_hedge
from backend.services.cross_market_attention import cross_market_attention
from backend.ml.market_gnn import MarketGNN
from backend.services.market_graph_state import build_graph_state
from backend.utils.symbols import safe_symbol
from backend.data.news_fetcher import NewsFetcher
from backend.ml.position_sizer import PositionSizer
from backend.ml.performance_memory import PerformanceMemory
from backend.services.trade_instruction import TradeInstruction
from backend.services.no_trade_zone import no_trade_zone
from backend.execution.execution_engine import ExecutionEngine
from backend.risk.capital_curve import rolling_sharpe





MODEL_VERSION = "v3_can_slim_htf"
MAX_DRAWDOWN = 0.25  # 25% Van Tharp kill switch

policy = RLPolicy()
sizer = PositionSizer()
perf_mem = PerformanceMemory()
instructor = TradeInstruction()
executor = ExecutionEngine()

# -------------------------------------------------
# SINGLE SYMBOL RUN
# -------------------------------------------------
async def run(symbol, timeframe, market_type):
    fetcher = MarketFetcher()

    df = fetcher.get_ohlcv(symbol, timeframe, market_type=market_type)
    htf_df = fetcher.get_ohlcv(symbol, "1h", market_type=market_type)
    if no_trade_zone(df):
        await broadcast({
            "symbol": symbol,
            "action": "IGNORE",
            "prediction": {
                "status": "NO_TRADE_ZONE",
                "reason": "Market compression / chop"
            }
        })
        return
    # ---------------- BUILD STATES ----------------
    states = []
    for i in range(50, len(df)):
        state_i = build_market_state(df.iloc[:i], htf_df=htf_df, symbol=symbol)
        vec = np.nan_to_num(state_i["vector"], nan=0.0, posinf=0.0, neginf=0.0)
        states.append(vec)

    safe = safe_symbol(symbol)
    model_path = f"backend/storage/models/{safe}_{MODEL_VERSION}.joblib"


    # -------- SAFE MODEL FALLBACK --------
    if not os.path.exists(model_path):
        fallback = f"backend/storage/models/{safe}.joblib"
        if os.path.exists(fallback):
            model_path = fallback
        else:
            print(f"[INFO] Training model for {symbol}")
            Trainer().train_and_save(symbol, states)

    predictor = Predictor(model_path)
    state = build_market_state(df, htf_df=htf_df, symbol=symbol)
    prediction = predictor.predict(state)

    # -------------------------------------------------
    # DAILY PnL GOVERNOR (CAPITAL BRAKE)
    # -------------------------------------------------
    daily_pnl = perf_mem.daily_pnl(datetime.utcnow().date())
    prediction["daily_pnl"] = daily_pnl


    # ------------- REGIME- SPECIFIC MoDEL-----------
    regime = prediction.get("regime", 0)
    regime_model = f"backend/storage/models/{safe}_{MODEL_VERSION}_r{regime}.joblib"
    if os.path.exists(regime_model):
        predictor = Predictor(regime_model)
        prediction = predictor.predict(state)

    # -------- CROSS MARKET --------
    if symbol != "BTC/USDT" and market_type == "crypto":
        btc_df = fetcher.get_ohlcv("BTC/USDT", timeframe, market_type="crypto")
        influence = cross_market_attention(btc_df, df)
        prediction["confidence"] *= (1 + influence)
    
    # -------- NEWS --------
    try:
        news = NewsFetcher()
        news_score = news.get_sentiment(symbol)
        # HARD SCALAR CONVERSION
        news_score = float(np.asarray(news_score).ravel()[0])
        prediction["news_score"] = news_score

        prediction["confidence"] *= (1 + 0.3 * news_score)
    except Exception:
        prediction["news_score"] = 0.0
    
    # -------- POLICY --------

    if not policy.allow_trade(prediction["confidence"]):
        action = "IGNORE"
    else:
        action = decide(prediction)
    
    
    executed = False  # FIX: Prevent double trade recording
    # -------------------------------------------------
    # TRADE INSTRUCTION GENERATION
    # -------------------------------------------------
    if action in ("BUY", "SELL"):

        exp_stats = perf_mem.expectancy()

        prediction["expectancy"] = float(exp_stats["expectancy"])
        prediction["win_rate"] = float(exp_stats["win_rate"])
        prediction["avg_win"] = float(exp_stats["avg_win"])
        prediction["avg_loss"] = float(exp_stats["avg_loss"])
        prediction["trade_count"] = float(exp_stats["trades"])

        expectancy_stats = exp_stats


        instruction = instructor.generate(
            symbol=symbol,
            prediction=prediction,
            expectancy_stats=expectancy_stats,
            daily_pnl=daily_pnl
        )

        prediction["instruction"] = instruction


    # -------- EXECUTION CONFIRMATION --------
    if "instruction" in prediction:

        order = executor.place_order(prediction["instruction"])
        fill = executor.confirm_fill(order["order_id"])

        if fill.get("filled", False):
            executed = True

            risk = max(abs(prediction.get("expected_move", 0.0)), 1e-6)

            perf_mem.record_trade(
                symbol=symbol,
                direction=action,
                confidence=prediction["confidence"],
                expected_move=prediction.get("expected_move", 0.0),
                risk=risk,
                pnl=fill.get("pnl", 0.0)
            )


    # -------- Synthetic fallback ONLY if not executed --------
    if action in ("BUY", "SELL") and not executed:

        risk = max(abs(prediction["expected_move"]), 1e-6)
        pnl = prediction["expected_move"] if action == "BUY" else -prediction["expected_move"]

        perf_mem.record_trade(
            symbol=symbol,
            direction=action,
            confidence=prediction["confidence"],
            expected_move=prediction["expected_move"],
            risk=risk,
            pnl=pnl
        )
    # -------------------------------------------------
    # DRAW DOWN KILL SWITCH (Van Tharp)
    # -------------------------------------------------
    max_dd = perf_mem.max_drawdown()
    prediction["max_drawdown"] = max_dd

    if max_dd > MAX_DRAWDOWN:
        action = "IGNORE"
        prediction["risk_status"] = "KILL_SWITCH_ACTIVE"
    
    # -------- CAPITAL CURVE (ADDED, NOT MOVED) --------
    returns = []
    for t in perf_mem.load_recent():
        try:
            r = float(np.asarray(t["R"]).ravel()[0])
            returns.append(r)
        except Exception:
            continue

    sharpe = rolling_sharpe(returns)
    prediction["rolling_sharpe"] = sharpe

    prediction.setdefault("risk_multiplier", 1.0)
    if sharpe < 0.5:
        prediction["risk_multiplier"] *= 0.5


    # -------------------------------------------------
    # HARD DAILY GOVERNOR (ABSOLUTE STOP)
    # -------------------------------------------------
    if daily_pnl >= instructor.daily_target:
        action = "IGNORE"
        prediction["risk_status"] = "DAILY_TARGET_REACHED"

    if daily_pnl <= instructor.daily_stop:
        action = "IGNORE"
        prediction["risk_status"] = "DAILY_STOP_LOSS"

    # -------------------------------------------------
    # DRAW DOWN ADAPTIVE RISK
    # -------------------------------------------------
    risk_multiplier = 1.0
    if max_dd > 0.10:
        risk_multiplier = 0.7
    if max_dd > 0.15:
        risk_multiplier = 0.5
    if max_dd > 0.20:
        risk_multiplier = 0.3

    prediction.setdefault("risk_multiplier", 1.0)
    prediction["risk_multiplier"] *= risk_multiplier


    # -------- POSITION SIZING --------
    expected_move_scalar = float(np.asarray(prediction["expected_move"]).ravel()[0])

    size = sizer.size_position(
        capital=100000,
        stop_distance=abs(expected_move_scalar)
    )

    prediction["position_size"] = float(np.asarray(size).ravel()[0]) * float(risk_multiplier)

    
    # -------- HEDGE --------
    hedge = suggest_hedge(prediction, prediction.get("regime", 0))
    if hedge:
        prediction["hedge"] = hedge
    
    # -------- MARKET GNN --------
    all_states = {symbol: state["vector"]}
    causality_matrix = [[1.0]]

    _, X, A = build_graph_state(all_states, causality_matrix)
    gnn = MarketGNN(X.shape[1])
    with torch.no_grad():
        network_scores = gnn(X, A)


    prediction["network_score"] = float(
        network_scores.detach().cpu().numpy().ravel()[0]
    )

    prediction["confidence"] *= prediction["network_score"]

    # -------- HARD NUMERIC SANITIZATION --------
    for k, v in prediction.items():
        try:
            if callable(v):
                continue
            prediction[k] = float(np.asarray(v).ravel()[0])
        except Exception:
            pass

    # -------- LOG & BROADCAST --------
    log_event(symbol, action, prediction["confidence"])

    await broadcast({
        "symbol": symbol,
        "action": action,
        "prediction": prediction
    })

# -------------------------------------------------
# MULTI-ASSET
# -------------------------------------------------
async def run_parallel(symbols, timeframe):
    tasks = [
        run(s["symbol"], timeframe, s["type"])
        for s in symbols
    ]
    await asyncio.gather(*tasks)

