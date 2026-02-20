import numpy as np

def candle_psychology_features(open_, high, low, close):
    """
    Steve Nison candle psychology encoding (numeric, ML-friendly)
    """
    body = abs(close - open_)
    range_ = max(high - low, 1e-6)

    upper_wick = high - max(open_, close)
    lower_wick = min(open_, close) - low

    body_ratio = body / range_
    upper_wick_ratio = upper_wick / range_
    lower_wick_ratio = lower_wick / range_

    polarity = np.sign(close - open_)  # +1 bullish, -1 bearish, 0 neutral

    return np.array([
        body_ratio,          # conviction
        upper_wick_ratio,    # rejection from above
        lower_wick_ratio,    # rejection from below
        polarity             # control
    ], dtype=float)

def candle_embedding(df, window=5):
    """
    Learns candlestick behavior as a vector
    EXTENDED with Steve Nison candle psychology
    Output is ALWAYS 1-D
    """
    candles = df.tail(window)

    # ---------------- EXISTING FEATURES (UNCHANGED) ----------------
    body = (candles["close"] - candles["open"]).to_numpy(dtype=float).reshape(-1)
    wick_up = (
        candles["high"]
        - candles[["open", "close"]].max(axis=1)
    ).to_numpy(dtype=float).reshape(-1)
    wick_dn = (
        candles[["open", "close"]].min(axis=1)
        - candles["low"]
    ).to_numpy(dtype=float).reshape(-1)

    body = body / (np.std(body) + 1e-6)
    wick_up = wick_up / (np.std(wick_up) + 1e-6)
    wick_dn = wick_dn / (np.std(wick_dn) + 1e-6)

    base_vec = np.concatenate([body, wick_up, wick_dn])

    # ---------------- NEW: STEVE NISON CANDLE PSYCHOLOGY ----------------
    # Candle range
    full_range = (candles["high"] - candles["low"]).to_numpy(dtype=float) + 1e-6

    # Body dominance (conviction vs indecision)
    body_ratio = np.abs(
        candles["close"] - candles["open"]
    ).to_numpy(dtype=float) / full_range

    # Upper / lower rejection dominance
    upper_reject = wick_up * (wick_up > wick_dn)
    lower_reject = wick_dn * (wick_dn > wick_up)

    # Directional intent (bull vs bear control)
    direction = np.sign(
        candles["close"] - candles["open"]
    ).to_numpy(dtype=float)

    # Normalize psychology features
    body_ratio = body_ratio / (np.std(body_ratio) + 1e-6)
    upper_reject = upper_reject / (np.std(upper_reject) + 1e-6)
    lower_reject = lower_reject / (np.std(lower_reject) + 1e-6)
    direction = direction / (np.std(direction) + 1e-6)

    psychology_vec = np.concatenate([
        body_ratio,
        upper_reject,
        lower_reject,
        direction
    ])

    # ---------------- FINAL VECTOR ----------------
    return np.concatenate([base_vec, psychology_vec]).reshape(-1)



def smc_embedding(df, lookback=20):
    """
    Learns SMC behavior (structure + liquidity)
    Output is ALWAYS 1-D
    """
    closes = df["close"].tail(lookback).to_numpy(dtype=float).reshape(-1)
    highs = df["high"].tail(lookback).to_numpy(dtype=float).reshape(-1)
    lows = df["low"].tail(lookback).to_numpy(dtype=float).reshape(-1)

    structure = np.diff(closes, prepend=closes[0])
    liquidity = highs - lows

    structure = structure / (np.std(structure) + 1e-6)
    liquidity = liquidity / (np.std(liquidity) + 1e-6)

    return np.concatenate([structure, liquidity]).reshape(-1)
