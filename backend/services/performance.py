import pandas as pd

def load_logs():
    return pd.read_csv("events.csv",
        names=["time","symbol","action","confidence"]
    )

def metrics():
    df = load_logs()
    return {
        "total_signals": len(df),
        "avg_confidence": float(df["confidence"].mean()),
        "long_ratio": float((df["action"]=="LONG").mean())
    }
