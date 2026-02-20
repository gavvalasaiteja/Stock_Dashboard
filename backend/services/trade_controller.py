class TradeController:
    def __init__(self):
        self.daily_pnl = 0.0

    def allow_trade(self, prediction):
        if self.daily_pnl >= 10:
            return False, "DAILY_TARGET_REACHED"

        if self.daily_pnl <= -5:
            return False, "DAILY_STOP_LOSS"

        if prediction["confidence"] < 0.6:
            return False, "LOW_CONFIDENCE"

        return True, "OK"

    def update_pnl(self, pnl):
        self.daily_pnl += pnl
