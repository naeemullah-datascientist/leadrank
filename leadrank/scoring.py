"""Hand-set weighted score (0-100) from recency, frequency and spend percentiles."""
import pandas as pd

DEFAULT_WEIGHTS = {"recency": 0.40, "frequency": 0.35, "spend": 0.25}


def weighted_score(feats: pd.DataFrame, weights=DEFAULT_WEIGHTS) -> pd.Series:
    assert abs(sum(weights.values()) - 1) < 1e-9, "weights must add up to 1"
    pct = pd.DataFrame({
        "recency": 1 - feats["recency"].rank(pct=True),   # more recent = better
        "frequency": feats["frequency"].rank(pct=True),
        "spend": feats["spend"].rank(pct=True),
    })
    return (sum(pct[c] * w for c, w in weights.items()) * 100).round(1)
