import numpy as np

def generate_synthetic(X, noise_scale=0.05):
    """
    X : numpy array (states)
    """
    if not isinstance(X, np.ndarray):
        raise ValueError("Synthetic expects numpy array")

    noise = np.random.randn(*X.shape) * noise_scale
    return X + noise

