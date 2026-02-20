def compute_ratios(fin):
    return {
        "roe": fin["profit"] / max(fin["equity"], 1),
        "debt_to_equity": fin["debt"] / max(fin["equity"], 1)
    }
