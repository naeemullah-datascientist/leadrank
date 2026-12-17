"""Build per-customer features before a cutoff date and a 'buys again in 90 days' label."""
import pandas as pd


def build_dataset(tx: pd.DataFrame, horizon_days: int = 90):
    cutoff = tx["InvoiceDate"].max() - pd.Timedelta(days=horizon_days)
    past = tx[tx["InvoiceDate"] <= cutoff]
    future = tx[tx["InvoiceDate"] > cutoff]

    g = past.groupby("CustomerID")
    feats = pd.DataFrame({
        "recency": (cutoff - g["InvoiceDate"].max()).dt.days,
        "frequency": g["Invoice"].nunique(),
        "spend": g["LineTotal"].sum(),
        "tenure": (cutoff - g["InvoiceDate"].min()).dt.days,
        "n_products": g["StockCode"].nunique(),
    })
    feats["avg_basket"] = feats["spend"] / feats["frequency"]
    feats["buys_again"] = feats.index.isin(future["CustomerID"].unique()).astype(int)
    return feats, cutoff
