import numpy as np

def calibrate(preds, outcomes):
    return np.corrcoef(preds, outcomes)[0,1]
