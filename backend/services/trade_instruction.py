class TradeInstruction:
    def __init__(
        self,
        min_confidence=0.6,
        daily_target=10.0,
        daily_stop=-5.0
    ):
        self.min_confidence = min_confidence
        self.daily_target = daily_target
        self.daily_stop = daily_stop

    def generate(
        self,
        symbol,
        prediction,
        expectancy_stats,
        daily_pnl=0.0
    ):
        # ---------------- HARD BLOCKS ----------------
        if daily_pnl >= self.daily_target:
            return {
                "status": "BLOCKED",
                "reason": "DAILY_TARGET_REACHED"
            }

        if daily_pnl <= self.daily_stop:
            return {
                "status": "BLOCKED",
                "reason": "DAILY_STOP_LOSS"
            }

        if prediction["confidence"] < self.min_confidence:
            return {
                "status": "BLOCKED",
                "reason": "LOW_CONFIDENCE"
            }

        if expectancy_stats["trades"] > 30 and expectancy_stats["expectancy"] <= 0:
            return {
                "status": "BLOCKED",
                "reason": "NEGATIVE_EXPECTANCY"
            }

        # ---------------- TRADE DIRECTION ----------------
        action = "BUY" if prediction["prob_up"] > 0.55 else "SELL"

        # ---------------- PRICE LOGIC (SIMPLE & SAFE) ----------------
        entry = "MARKET"
        stop_loss = abs(prediction["expected_move"]) * 1.2
        target = abs(prediction["expected_move"]) * 2.0

        reasons = []
        if prediction.get("htf_alignment", 1.0) > 0:
            reasons.append("HTF aligned")
        if prediction["confidence"] > 0.7:
            reasons.append("High confidence")
        if expectancy_stats["expectancy"] > 0:
            reasons.append("Positive expectancy")

        return {
            "status": "TRADE_ALLOWED",
            "symbol": symbol,
            "action": action,
            "entry": entry,
            "stop_loss": round(stop_loss, 2),
            "target": round(target, 2),
            "confidence": round(prediction["confidence"], 2),
            "expectancy": round(expectancy_stats["expectancy"], 3),
            "instruction": f"{action} with discipline",
            "reason": reasons
        }
