import torch
import torch.nn as nn

class MarketGNN(nn.Module):
    def __init__(self, node_dim):
        super().__init__()
        self.fc1 = nn.Linear(node_dim, node_dim)
        self.fc2 = nn.Linear(node_dim, 1)

    def forward(self, node_features, adj_matrix):
        """
        node_features: [N, D]
        adj_matrix: [N, N]
        """
        agg = torch.matmul(adj_matrix, node_features)
        x = torch.relu(self.fc1(agg))
        return torch.sigmoid(self.fc2(x)).squeeze()
