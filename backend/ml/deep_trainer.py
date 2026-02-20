import torch
from backend.ml.deep_models import LSTMModel, TransformerEncoder

def train_lstm(X):
    model = LSTMModel(X.shape[-1])
    torch.save(model.state_dict(), "backend/storage/models/lstm_direction.pt")
    return model

def train_transformer(X):
    model = TransformerEncoder(X.shape[-1])
    torch.save(model.state_dict(), "backend/storage/models/transformer_encoder.pt")
    return model
