import itertools
from backend.services.causality import granger

def build_causality_graph(market_data):
    graph = {}

    for a, b in itertools.permutations(market_data.keys(), 2):
        score = granger(
            market_data[a]["close"],
            market_data[b]["close"]
        )
        graph[f"{a} → {b}"] = score

    return graph
