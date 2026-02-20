import os
import joblib
import numpy as np
import pandas as pd
from backend.ml.pattern_embeddings import candle_embedding
from backend.ml.model import MarketModels
from backend.ml.synthetic_market import generate_synthetic
from backend.utils.symbols import safe_symbol
from sklearn.preprocessing import StandardScaler


MODEL_DIR = "backend/storage/models"
MODEL_VERSION = "v3_can_slim_htf"


class Trainer:
    def train_and_save(self, symbol, states, use_synthetic=True):
        """
        states: list of numeric market state vectors
        """
        os.makedirs(MODEL_DIR, exist_ok=True)

        X_real = np.array(states, dtype=float)

        # ---- FIX: NaN sanitation ----
        X_real = np.nan_to_num(X_real, nan=0.0, posinf=0.0, neginf=0.0)


        # ---------------- SYNTHETIC AUGMENTATION ----------------
        if use_synthetic:
            X_syn = generate_synthetic(X_real)
            X = np.vstack([X_real, X_syn])
        else:
            X = X_real

        # ---------------- TARGETS (VALID PLACEHOLDERS) ----------
        delta = np.diff(X[:, 0], prepend=X[0, 0])
        # ---------------- CANDLE SANITY CHECK ----------------
        CANDLE_DIM = candle_embedding(pd.DataFrame({
            "open": [0]*5, "high": [0]*5,
            "low": [0]*5, "close": [0]*5,
            "volume":[0]*5
            })).shape[0]

        candle_energy = np.mean(np.abs(X[:, :CANDLE_DIM]), axis=1)

        # sanity: candles should matter more when price actually moves
        correlation = np.corrcoef(candle_energy, np.abs(delta))[0, 1]

        if np.isnan(correlation) or correlation < 0.05:
            print(f"[WARN] Weak candle-price correlation for {symbol}: {correlation:.3f}")
        else:
            print(f"[OK] Candle intelligence aligned: corr={correlation:.3f}")

        threshold = np.std(delta) * 0.1  # discipline threshold

        y_dir = (delta > threshold).astype(int)

        y_mag = np.diff(X[:, 0], prepend=X[0, 0])
        y_regime = np.random.randint(0, 4, len(X))

        scaler = StandardScaler()
        X = scaler.fit_transform(X)

        models = MarketModels()
        models.scaler = scaler

        models.fit(X, y_dir, y_mag, y_regime)

        probs = models.direction.predict_proba(X)

        # instead of argmax only
        bullish_prob = probs[:, 1].mean()
        bearish_prob = probs[:, 0].mean()

        edge = abs(bullish_prob - bearish_prob)

        uncertainty = 1 - edge
        models.uncertainty = float(uncertainty)

        
        
        regime = int(np.bincount(y_regime).argmax())

        # ---------------- SAFE SAVE PATH ------------------------
        safe = safe_symbol(symbol)
        path = f"{MODEL_DIR}/{safe}_{MODEL_VERSION}_r{regime}.joblib"

        joblib.dump(models, path)
        print(f"[MODEL SAVED] {path}")


        # ---------------- CLEAN VERSIONING FIX ----------------
        base_path = f"{MODEL_DIR}/{safe}_{MODEL_VERSION}.joblib"
        joblib.dump(models, base_path)
        print(f"[BASE MODEL ALIAS SAVED] {base_path}")

        return path