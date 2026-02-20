def suggest_hedge(prediction, regime):
    """
    Returns hedge suggestion or None
    """
    REGIME_MAP = {0:"TREND",1:"RANGE",2:"VOLATILITY",3:"LIQUIDITY"}
    regime_name = REGIME_MAP.get(regime, "TREND")

    if prediction["confidence"] < 0.4:
        return {"action": "HEDGE", "type": "REDUCE_EXPOSURE"}

    if regime_name in ["VOLATILITY", "LIQUIDITY"]:
        return {"action": "HEDGE", "type": "INVERSE_POSITION"}


    if prediction.get("network_score", 1) < 0.6:
        return {"action": "HEDGE", "type": "CROSS_ASSET"}

    return None
