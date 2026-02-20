'''
def decide(pred):
    edge = (pred["prob_up"] - pred["prob_down"]) * pred["confidence"]
    if edge > 0.25:
        return "LONG"
    if edge < -0.25:
        return "SHORT"
    if abs(edge) > 0.1:
        return "WAIT"
    return "IGNORE"
'''
def decide(pred, disagreement_score=0.0):
    if disagreement_score > 0.25:
        return "IGNORE"

    edge = pred["prob_up"] * pred["confidence"]
    if edge > 0.6: return "BUY"
    if edge < 0.4: return "SELL"
    return "WAIT"
