import numpy as np

def cross_market_attention(source_df, target_df, window=20):
    """
    Computes how much source market (e.g. BTC) should
    influence target market (ALT) at current time
    """

    src_ret = np.abs(source_df["close"].pct_change()).tail(window).values
    tgt_ret = np.abs(target_df["close"].pct_change()).tail(window).values

    # Convert to clean numpy arrays
    src_ret = np.nan_to_num(src_ret, nan=0.0)
    tgt_ret = np.nan_to_num(tgt_ret, nan=0.0)

    if len(src_ret) < 2 or len(tgt_ret) < 2:
        return 0.0

    corr_matrix = np.corrcoef(src_ret, tgt_ret)

    if corr_matrix.shape != (2, 2):
        return 0.0

    influence = float(corr_matrix[0, 1])

    if np.isnan(influence):
        return 0.0

    return max(0.0, influence)
