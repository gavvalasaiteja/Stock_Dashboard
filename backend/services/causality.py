import numpy as np
import pandas as pd

def granger(x, y, lag=3):
    """
    Simple Granger-style causality score
    """
    from numpy.linalg import lstsq

    X = np.column_stack([x.shift(i) for i in range(1, lag+1)])
    Y = y.values[lag:]

    X = X[lag:]
    coef, _, _, _ = lstsq(X, Y, rcond=None)
    return np.sum(np.abs(coef))
