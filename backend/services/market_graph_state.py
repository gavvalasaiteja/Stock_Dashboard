import numpy as np
import torch

def build_graph_state(states_dict, causality_matrix):
    """
    states_dict: {symbol: state_vector}
    causality_matrix: NxN numpy array
    """
    symbols = list(states_dict.keys())
    X = torch.tensor(np.array([states_dict[s] for s in symbols]), dtype=torch.float32)
    A = torch.tensor(causality_matrix, dtype=torch.float32)
    return symbols, X, A
