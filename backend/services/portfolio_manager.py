class Portfolio:
    def __init__(self):
        self.trades = []

    def record(self, action, prediction):
        self.trades.append({
            "action": action,
            "prediction": prediction
        })
