import pandas as pd
import numpy as np
from backend.ml.feature_engineering import build_market_state
from backend.services.attention import attention_weights
from backend.services.attention_rollout import attention_rollout


def replay(symbol, df, model_path, start=50):
    from backend.ml.predictor import Predictor
    predictor = Predictor(model_path)

    history = []
    for i in range(start, len(df)):
        slice_df = df.iloc[:i]

        state = build_market_state(slice_df)
        pred = predictor.predict(state)
        attn = attention_weights(slice_df)

        # fake attention matrices for now (real ones come from Transformer)
        attn_matrices = [np.eye(len(df)) for _ in range(3)]
        rollout = attention_rollout(attn_matrices)


        history.append({
            "index": i,
            "price": float(df["close"].iloc[i]),
            "prediction": pred,
            "attention": attn,
            "attention_rollout": rollout[-len(attn):].tolist()

        })

    return pd.DataFrame(history)
