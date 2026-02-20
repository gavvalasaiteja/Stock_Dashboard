import numpy as np

def disagreement(preds):
    values = [p["prob_up_mean"] for p in preds]
    return np.std(values)
