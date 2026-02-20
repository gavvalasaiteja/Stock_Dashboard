import os
import joblib
import numpy as np
from backend.ml.causal_head import CausalHead


class Predictor:
    def __init__(self, model_path, mc_runs=20):
        if not os.path.exists(model_path) or os.path.getsize(model_path) == 0:
            raise FileNotFoundError(f"Model file invalid: {model_path}")

        self.models = joblib.load(model_path)
        self.mc_runs = mc_runs
    

    def predict(self, state):
        """
        state: dict with keys
          - "vector"
          - "causal_score"
        """

        x = np.asarray(state["vector"], dtype=float).reshape(1, -1)
        if hasattr(self.models, "scaler"):
            x = self.models.scaler.transform(x)   

        causal_score = state.get("causal_score", 0.0)

        probs = []
        for _ in range(self.mc_runs):
            x = np.nan_to_num(x, nan=0.0, posinf=0.0, neginf=0.0)
            p = self.models.direction.predict_proba(x)[0]
            probs.append(p[1])  # prob_up

        probs = np.array(probs)

        # ---------------- BASE PREDICTION ----------------
        prob_up_mean = probs.mean()
        prob_up_std = probs.std()

        # ---------------- CAUSAL ADJUSTMENT ----------------
        causal = CausalHead()
        prob_up_adj = causal.apply(prob_up_mean, causal_score)

        # ---------------- OTHER HEADS ----------------
        move = float(np.asarray(self.models.magnitude.predict(x)).ravel()[0])
        regime = int(np.asarray(self.models.regime.predict(x)).ravel()[0])
        anomaly = float(np.asarray(self.models.anomaly.decision_function(x)).ravel()[0])

        # ---------------- CONFIDENCE ----------------
        confidence = float(max(0.0, float(1.0 - prob_up_std)))


        # ---------------- MULTI-TIMEFRAME DISCIPLINE ----------------
        htf_alignment = state.get("htf_alignment", 1.0)

        if htf_alignment < 0:
         # counter-trend trade → reduce conviction
            confidence *= 0.6
            prob_up_adj *= 0.7

        # ---------------- DISCIPLINE FILTER ----------------
        # High uncertainty = reduce confidence automatically
        discipline_factor = max(0.2, confidence)

        prob_up_adj = prob_up_adj * discipline_factor

        return {
            "prob_up": float(np.asarray(prob_up_adj).ravel()[0]),
            "prob_down": float(1.0 - float(np.asarray(prob_up_adj).ravel()[0])),
            "prob_up_std": float(prob_up_std),
            "expected_move": float(move),
            "regime": int(regime),
            "confidence": float(confidence),
            "anomaly": float(anomaly)
        }