import numpy as np
from backend.data.indicators import atr, volatility
from backend.ml.pattern_embeddings import candle_embedding, smc_embedding
from backend.data.indicators import rsi, macd_hist, volume_confirmation
from backend.fundamentals.fundamental_state import build_fundamental_state


# ---------------- FUNDAMENTAL CACHE (NEW) ----------------
_fundamental_cache = {}

def get_fundamental_vector(symbol):
    if symbol not in _fundamental_cache:
        _fundamental_cache[symbol] = build_fundamental_state(symbol)
    return _fundamental_cache[symbol]


# -------------------------------------------------
# BASIC PRICE STATES
# -------------------------------------------------

def price_action_state(df):
    body = abs(df["close"].iloc[-1] - df["open"].iloc[-1])
    range_ = df["high"].iloc[-1] - df["low"].iloc[-1]
    arr = np.array([
        body / (range_ + 1e-6),
        (df["close"].iloc[-1] - df["low"].iloc[-1]) / (range_ + 1e-6)
    ], dtype=float)
    return arr.reshape(-1)


def structure_state(df):
    y = df["close"].values
    x = np.arange(len(y))
    slope = np.polyfit(x, y, 1)[0]
    return np.array([slope], dtype=float).reshape(-1)


def momentum_state(df):
    diff = df["close"].diff().values
    val = np.nanmean(diff)
    return np.array([val], dtype=float).reshape(-1)


def volatility_state(df):
    v = volatility(df)
    if hasattr(v, "__len__"):
        v = np.nanmean(v)
    return np.array([float(np.asarray(v).ravel()[0])], dtype=float).reshape(-1)


def liquidity_state(df):
    oc_max = df[["open", "close"]].max(axis=1).values
    wick = float(np.nanmean(df["high"].values - oc_max))
    return np.array([wick], dtype=float).reshape(-1)


def context_state(df):
    trend_strength = float(abs(float(df["close"].iloc[-1]) - float(df["close"].mean())))
    return np.array([np.tanh(trend_strength)], dtype=float).reshape(-1)


# -------------------------------------------------
# MULTI-TIMEFRAME ALIGNMENT
# -------------------------------------------------

def htf_alignment_state(ltf_df, htf_df):
    if htf_df is None:
        return np.array([0.0], dtype=float)

    ltf_slope = np.polyfit(
        np.arange(len(ltf_df["close"])),
        ltf_df["close"].values,
        1
    )[0]

    htf_slope = np.polyfit(
        np.arange(len(htf_df["close"])),
        htf_df["close"].values,
        1
    )[0]

    alignment = np.sign(ltf_slope) * np.sign(htf_slope)
    return np.array([alignment], dtype=float)


def oneil_relative_strength(df, lookback=50):
    if len(df) < lookback:
        return np.array([0.0], dtype=float)

    recent_return = df["close"].iloc[-1] / df["close"].iloc[-lookback] - 1
    return np.array([np.tanh(recent_return * 5)], dtype=float)


def breakout_state(df, lookback=20):
    high_range = df["high"].rolling(lookback).max()

    if len(high_range) < lookback:
        return np.array([0.0], dtype=float)

    last_high = float(high_range.iloc[-2])
    last_close = float(df["close"].iloc[-1])

    breakout = last_close >= last_high

    return np.array([1.0 if breakout else 0.0], dtype=float)


# -------------------------------------------------
# MAIN FEATURE BUILDER
# -------------------------------------------------

def build_market_state(df, causal_score=0.0, htf_df=None, symbol=None):

    # -------- CORE STATES --------
    base = np.concatenate([
        price_action_state(df),
        structure_state(df),
        momentum_state(df),
        volatility_state(df),
        liquidity_state(df),
        context_state(df)
    ])

    # -------- FUNDAMENTAL LAYER (IMMUTABLE TRUTH) --------
    if symbol is not None:
        fundamental_vec = get_fundamental_vector(symbol)
    else:
        fundamental_vec = np.zeros(3, dtype=float)

    # -------- JOHN MURPHY CONFIRMATION --------
    rsi_val = float(np.asarray(rsi(df)).ravel()[0])
    macd_val = float(np.asarray(macd_hist(df)).ravel()[0])
    vol_conf = float(np.asarray(volume_confirmation(df)).ravel()[0])

    indicator_vec = np.array([
        rsi_val / 100.0,
        np.tanh(macd_val),
        np.tanh(vol_conf - 1.0)
    ], dtype=float)


    # -------- MULTI TIMEFRAME --------
    if htf_df is not None:
        htf_vec = htf_alignment_state(df, htf_df)
    else:
        htf_vec = np.array([0.0], dtype=float)

    htf_alignment_value = float(htf_vec[0])

    # -------- PATTERN INTELLIGENCE --------
    candle_vec = np.asarray(candle_embedding(df), dtype=float).reshape(-1)
    smc_vec = np.asarray(smc_embedding(df), dtype=float).reshape(-1)
    oneil_rs = oneil_relative_strength(df)
    breakout_vec = breakout_state(df)

    # -------- FINAL VECTOR --------
    vec = np.concatenate([
        base,
        candle_vec,
        smc_vec,
        indicator_vec,
        htf_vec,
        oneil_rs,
        breakout_vec,
        fundamental_vec
    ])

    vec = np.nan_to_num(vec, nan=0.0, posinf=0.0, neginf=0.0)

    return {
        "vector": vec.astype(float),
        "causal_score": float(causal_score),
        "htf_alignment": htf_alignment_value
    }
