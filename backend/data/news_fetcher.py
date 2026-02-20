import requests
import numpy as np
from datetime import datetime, timedelta

try:
    from textblob import TextBlob
except ImportError:
    TextBlob = None


class NewsFetcher:
    """
    Autonomous News Intelligence Engine
    """

    def __init__(self, api_key=None):
        self.api_key = api_key  # optional (NewsAPI, GNews, etc.)

    def fetch_news(self, symbol: str, hours=24):
        """
        Fetch recent news related to the symbol
        """
        if not self.api_key:
            return []

        query = symbol.replace("/", " ")
        url = "https://newsapi.org/v2/everything"

        params = {
            "q": query,
            "from": (datetime.utcnow() - timedelta(hours=hours)).isoformat(),
            "language": "en",
            "sortBy": "relevancy",
            "apiKey": self.api_key
        }

        try:
            res = requests.get(url, params=params, timeout=10)
            data = res.json()
            return data.get("articles", [])
        except Exception:
            return []

    def sentiment_score(self, text: str) -> float:
        """
        NLP sentiment score [-1, +1]
        """
        if not TextBlob or not text:
            return 0.0

        return float(TextBlob(text).sentiment.polarity)

    def get_sentiment(self, symbol: str) -> float:
        """
        Final aggregated sentiment score
        """
        articles = self.fetch_news(symbol)
        if not articles:
            return 0.0

        scores = []
        for a in articles:
            text = f"{a.get('title','')} {a.get('description','')}"
            s = self.sentiment_score(text)
            scores.append(s)

        if not scores:
            return 0.0

        # Robust aggregation
        return float(np.clip(np.tanh(np.mean(scores)), -0.3, 0.3))

