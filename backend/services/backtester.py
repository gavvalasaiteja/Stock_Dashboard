def backtest(predictions):
    wins, losses = 0, 0
    for p in predictions:
        if p["prob_up"] > 0.6:
            wins += 1
        else:
            losses += 1

    return {
        "win_rate": wins / max(1, wins + losses),
        "trades": wins + losses
    }

