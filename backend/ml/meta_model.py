import numpy as np
from sklearn.linear_model import LogisticRegression

class MetaModel:
    def __init__(self):
        self.model = LogisticRegression()

    def train(self, base_preds, outcomes):
        self.model.fit(base_preds, outcomes)

    def weight(self, preds):
        return self.model.predict_proba([preds])[0][1]
