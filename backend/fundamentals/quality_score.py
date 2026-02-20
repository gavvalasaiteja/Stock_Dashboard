def quality_score(ratios):
    score = 0
    if ratios["roe"] > 0.15: score += 1
    if ratios["debt_to_equity"] < 0.5: score += 1
    return score / 2
