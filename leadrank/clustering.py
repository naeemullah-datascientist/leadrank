"""Compare K-Means, DBSCAN and hierarchical clustering on log-scaled RFM features."""
import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN, AgglomerativeClustering, KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

RFM = ["recency", "frequency", "spend"]


def _scaled(feats: pd.DataFrame) -> np.ndarray:
    return StandardScaler().fit_transform(np.log1p(feats[RFM]))


def _sil(X, labels, sample=5000, seed=42):
    mask = labels != -1                       # ignore DBSCAN noise
    if len(set(labels[mask])) < 2:
        return float("nan")
    n = min(sample, mask.sum())
    return float(silhouette_score(X[mask], labels[mask], sample_size=n, random_state=seed))


def compare_methods(feats: pd.DataFrame, k_range=range(2, 9), seed=42):
    X = _scaled(feats)
    results = []

    best_k, best_s, best_labels = None, -1, None
    for k in k_range:
        labels = KMeans(n_clusters=k, n_init=10, random_state=seed).fit_predict(X)
        s = _sil(X, labels)
        if s > best_s:
            best_k, best_s, best_labels = k, s, labels
    results.append({"method": f"K-Means (k={best_k})", "silhouette": best_s})

    best_db = (None, -1)
    for eps in (0.3, 0.5, 0.7, 0.9):
        labels = DBSCAN(eps=eps, min_samples=10).fit_predict(X)
        s = _sil(X, labels)
        if not np.isnan(s) and s > best_db[1]:
            best_db = (eps, s)
    results.append({"method": f"DBSCAN (eps={best_db[0]})", "silhouette": best_db[1]})

    rng = np.random.default_rng(seed)
    idx = rng.choice(len(X), size=min(5000, len(X)), replace=False)   # hierarchical is O(n^2)
    labels = AgglomerativeClustering(n_clusters=best_k, linkage="ward").fit_predict(X[idx])
    results.append({"method": f"Hierarchical (ward, k={best_k})", "silhouette": _sil(X[idx], labels)})

    return pd.DataFrame(results), best_labels, best_k


def name_segments(feats: pd.DataFrame, labels) -> pd.Series:
    """Rank clusters by mean spend and give them readable names."""
    f = feats.assign(cluster=labels)
    order = f.groupby("cluster")["spend"].mean().sort_values(ascending=False).index
    names = ["Champions", "Loyal", "Promising", "Needs attention", "At risk",
             "Hibernating", "Lost", "Low value"]
    mapping = {c: names[i] if i < len(names) else f"Segment {i+1}" for i, c in enumerate(order)}
    return f["cluster"].map(mapping)
