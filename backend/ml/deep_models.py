import torch
import torch.nn as nn

# ---------- LSTM ----------
class LSTMModel(nn.Module):
    def __init__(self, input_size):
        super().__init__()
        self.lstm = nn.LSTM(input_size, 64, batch_first=True)
        self.fc = nn.Linear(64, 1)

    def forward(self, x):
        out, _ = self.lstm(x)
        return torch.sigmoid(self.fc(out[:, -1, :]))

# ---------- TRANSFORMER ----------
class TransformerEncoder(nn.Module):
    def __init__(self, input_size):
        super().__init__()
        encoder = nn.TransformerEncoderLayer(d_model=input_size, nhead=2)
        self.encoder = nn.TransformerEncoder(encoder, num_layers=2)
        self.fc = nn.Linear(input_size, 1)

    def forward(self, x):
        out = self.encoder(x)
        return torch.sigmoid(self.fc(out.mean(dim=1)))
