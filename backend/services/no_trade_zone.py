import numpy as np

def no_trade_zone(df):
    high = df["high"].rolling(20).max()
    low = df["low"].rolling(20).min()

    range_width = float((high - low).iloc[-1])
    atr_series = (df["high"] - df["low"]).rolling(14).mean()
    atr = float(atr_series.iloc[-1])

    if np.isnan(range_width) or np.isnan(atr):
        return False

    if range_width < atr * 1.2:
        return True

    return False
