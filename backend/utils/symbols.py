def safe_symbol(symbol: str) -> str:
    return (
        symbol
        .replace("/", "_")
        .replace("=", "_")
        .replace("^", "")
    )
