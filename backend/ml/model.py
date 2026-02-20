from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.ensemble import RandomForestClassifier, IsolationForest



class MarketModels:
    
    def __init__(self):
        self.direction = LogisticRegression(max_iter=500,solver="lbfgs")
        self.magnitude = Ridge()
        self.regime = RandomForestClassifier()
        self.anomaly = IsolationForest()
        
    def fit(self, X, y_dir, y_mag, y_regime):
        self.direction.fit(X, y_dir)
        self.magnitude.fit(X, y_mag)
        self.regime.fit(X, y_regime)
        self.anomaly.fit(X)
