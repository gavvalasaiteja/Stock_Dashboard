import numpy as np

def rolling_sharpe(returns, window=20):
    if len(returns) < window:
        return 0.0
    r = np.array(returns[-window:])
    return r.mean() / (r.std() + 1e-6)
