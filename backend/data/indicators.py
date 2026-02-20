import numpy as np
import pandas as pd


def atr(df, period=14):
    tr = df["high"] - df["low"]
    return tr.rolling(period).mean().iloc[-1]

def volatility(df):
    return df["close"].pct_change().std()

def normalized_return(df):
    return np.log(df["close"].iloc[-1] / df["close"].iloc[-2])
def rsi(df, period=14):
    delta = df["close"].diff()
    gain = np.where(delta > 0, delta, 0.0)
    loss = np.where(delta < 0, -delta, 0.0)

    avg_gain = pd.Series(gain).rolling(period).mean()
    avg_loss = pd.Series(loss).rolling(period).mean() + 1e-6

    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))

    return rsi.iloc[-1]
def macd_hist(df):
    ema12 = df["close"].ewm(span=12).mean()
    ema26 = df["close"].ewm(span=26).mean()

    macd = ema12 - ema26
    signal = macd.ewm(span=9).mean()

    return (macd - signal).iloc[-1]
def volume_confirmation(df, period=20):
    avg_vol = df["volume"].rolling(period).mean()
    return (df["volume"].iloc[-1] / (avg_vol.iloc[-1] + 1e-6))
