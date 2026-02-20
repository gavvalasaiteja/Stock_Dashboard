import numpy as np

class CausalHead:
    def __init__(self, weight=0.3):
        self.weight = weight

    def apply(self, base_prob, causal_score):
        """
        Boost or suppress probability based on causal influence
        """
        return np.clip(
            base_prob * (1 + self.weight * causal_score),
            0.0, 1.0
        )
