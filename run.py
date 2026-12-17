"""LeadRank: customer segmentation and lead scoring on UCI Online Retail II.

Usage:  python run.py --data online_retail_II.xlsx [--top 50] [--workers 8]
"""
import argparse
import json
import time
from datetime import datetime
from pathlib import Path

import pandas as pd

from leadrank.clustering import compare_methods, name_segments
from leadrank.data import load_transactions
from leadrank.export import to_sheets
from leadrank.features import build_dataset
from leadrank.models import compare_models
from leadrank.notes import generate_notes
from leadrank.scoring import weighted_score

ACTIONS = {"Champions": "Offer loyalty reward", "Loyal": "Upsell related products",
           "Promising": "Send onboarding offer", "Needs attention": "Personal check-in",
           "At risk": "Win-back discount", "Hibernating": "Re-engagement email",
           "Lost": "Low-cost reminder", "Low value": "Newsletter only"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--top", type=int, default=50)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out", default="outputs")
    a = ap.parse_args()
    start = time.perf_counter()
    out = Path(a.out); out.mkdir(exist_ok=True)

    tx = load_transactions(a.data)
    feats, cutoff = build_dataset(tx)
    print(f"{len(tx):,} transactions, {len(feats):,} customers, cutoff {cutoff.date()}")

    cluster_res, labels, k = compare_methods(feats)
    feats["segment"] = name_segments(feats, labels)
    feats["score"] = weighted_score(feats)
    model_res, proba = compare_models(feats, feats["score"])
    feats["buy_chance"] = proba.round(3)
    feats["action"] = feats["segment"].map(ACTIONS)

    top = feats.sort_values("score", ascending=False).head(a.top)
    notes, timing = generate_notes(top, workers=a.workers)
    feats.loc[top.index, "llm_note"] = notes

    leads = feats.reset_index()[["CustomerID", "recency", "frequency", "spend", "segment",
                                 "score", "buy_chance", "action", "llm_note"]]
    segments = (feats.groupby("segment").agg(customers=("score", "size"),
                avg_spend=("spend", "mean"), avg_score=("score", "mean")).round(1).reset_index())
    results = pd.concat([cluster_res, model_res], ignore_index=True)
    results = results[["method", "silhouette", "roc_auc", "f1", "precision_top10"]]
    num = ["silhouette", "roc_auc", "f1", "precision_top10"]
    results[num] = results[num].astype(float).round(3)
    runtime = round(time.perf_counter() - start, 1)
    log = [{"date": datetime.now().isoformat(timespec="seconds"), "rows": len(leads),
            "runtime_s": runtime, "status": "ok"}]

    for name, df in [("leads", leads), ("segments", segments), ("model_results", results)]:
        df.to_csv(out / f"{name}.csv", index=False)
    (out / "threading.json").write_text(json.dumps(timing, indent=2))

    print("\nClustering and models:\n", results.to_string(index=False))
    print("\nThreading:", timing or "skipped (no OPENAI_API_KEY set)")
    print("Sheets:", to_sheets({"leads": leads.fillna("").to_dict("records"),
                                "segments": segments.to_dict("records"),
                                "results": results.fillna("").to_dict("records"),
                                "log": log}))


if __name__ == "__main__":
    main()
