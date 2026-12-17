"""Compare the hand-set weighted score with logistic regression and XGBoost."""
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

FEATURES = ["recency", "frequency", "spend", "tenure", "n_products", "avg_basket"]


def precision_at_top(y_true, scores, frac=0.10):
    n = max(1, int(len(scores) * frac))
    top = np.argsort(-np.asarray(scores))[:n]
    return float(np.asarray(y_true)[top].mean())


def _metrics(name, y, p):
    return {"method": name, "roc_auc": roc_auc_score(y, p),
            "f1": f1_score(y, (p >= 0.5).astype(int)),
            "precision_top10": precision_at_top(y, p)}


def compare_models(feats: pd.DataFrame, score: pd.Series, seed=42):
    X = np.log1p(feats[FEATURES])
    y = feats["buys_again"]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, stratify=y, random_state=seed)

    rows = [_metrics("Weighted score (hand-set)", y_te, score.loc[X_te.index] / 100)]

    logreg = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    logreg.fit(X_tr, y_tr)
    rows.append(_metrics("Logistic regression", y_te, logreg.predict_proba(X_te)[:, 1]))

    xgb = XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.05,
                        subsample=0.9, colsample_bytree=0.9, eval_metric="logloss",
                        random_state=seed)
    xgb.fit(X_tr, y_tr)
    rows.append(_metrics("XGBoost", y_te, xgb.predict_proba(X_te)[:, 1]))

    xgb_all = xgb.fit(X, y)                      # refit on everything for final scoring
    proba = pd.Series(xgb_all.predict_proba(X)[:, 1], index=X.index)
    return pd.DataFrame(rows).round(3), proba
