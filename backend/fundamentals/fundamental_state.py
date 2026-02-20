import numpy as np
from .financial_fetcher import fetch_financials
from .ratio_engine import compute_ratios
from .quality_score import quality_score

def build_fundamental_state(symbol):
    fin = fetch_financials(symbol)
    ratios = compute_ratios(fin)
    quality = quality_score(ratios)

    return np.array([
        ratios["roe"],
        ratios["debt_to_equity"],
        quality
    ], dtype=float)
