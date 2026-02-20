import numpy as np

def attention_rollout(attention_matrix):
    """
    attention_matrix: [layers, time, time]
    """
    rollout = attention_matrix[0]
    for i in range(1, len(attention_matrix)):
        rollout = rollout @ attention_matrix[i]
    return rollout.mean(axis=0)
