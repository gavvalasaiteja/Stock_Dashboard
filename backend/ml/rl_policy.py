from backend.services.policy_tracker import log_policy

class RLPolicy:
    def __init__(self):
        self.aggression = 0.5

    def update(self, reward):
        self.aggression += 0.01 * reward
        self.aggression = max(0.1, min(1.0, self.aggression))
        log_policy(self.aggression)

    def allow_trade(self, confidence):
        return confidence > (1 - self.aggression)
