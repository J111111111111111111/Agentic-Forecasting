"""Minimal local-Codex/GitHub connection smoke test; not a forecast."""

def unchanged_price_forecast(last_observed_level: float) -> float:
    """Return the unchanged-price benchmark, with no market-data access."""
    if last_observed_level <= 0:
        raise ValueError("level must be positive")
    return float(last_observed_level)


if __name__ == "__main__":
    assert unchanged_price_forecast(100.0) == 100.0
    print("smoke test passed")
