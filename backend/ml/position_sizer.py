class PositionSizer:
    def __init__(self, risk_per_trade=0.01, max_drawdown=0.2):
        self.risk_per_trade = risk_per_trade
        self.max_drawdown = max_drawdown

    def size_position(self, capital, stop_distance):
        if stop_distance <= 0:
            return 0.0

        risk_amount = capital * self.risk_per_trade
        return risk_amount / stop_distance
