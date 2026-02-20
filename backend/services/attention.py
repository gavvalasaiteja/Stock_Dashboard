import numpy as np

def attention_weights(df, window=20):
    returns = np.abs(df["close"].diff().fillna(0))
    weights = returns[-window:]
    return (weights / weights.sum()).values.tolist()
