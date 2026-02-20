class CapitalSim:
    def __init__(self, capital=1000):
        self.capital = capital

    def apply(self, action, confidence):
        if action == "LONG":
            self.capital *= (1 + 0.01 * confidence)
        elif action == "SHORT":
            self.capital *= (1 - 0.01 * confidence)
        return self.capital
