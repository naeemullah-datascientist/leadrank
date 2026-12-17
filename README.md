# LeadRank

Customer segmentation and lead scoring on real e-commerce transactions (UCI Online Retail II).

## What it does
1. **Data**: cleans ~1M transactions (drops cancellations, returns and rows without a customer ID).
2. **Clustering**: groups customers on log-scaled recency, frequency and spend, and compares
   K-Means, DBSCAN and hierarchical clustering by silhouette score.
3. **Weighted score**: rates each customer 0-100 (recency 40%, frequency 35%, spend 25%).
4. **Classification**: predicts who buys again in the next 90 days, and compares the hand-set
   score with logistic regression and XGBoost (ROC-AUC, F1, precision in the top 10%).
5. **Multi-threading**: writes short LLM sales notes for the top customers, timed with one
   thread vs `ThreadPoolExecutor`.
6. **Google Sheets via Apps Script**: Leads, Segments, Model results and Run log tabs,
   rows coloured by score, a daily refresh and a summary Google Doc.

## Run
```bash
pip install -r requirements.txt
# download online_retail_II.xlsx from https://archive.ics.uci.edu/dataset/502/online+retail+ii
export OPENAI_API_KEY=...            # optional: LLM notes + threading benchmark
export LEADRANK_SHEETS_URL=...       # optional: Apps Script web app URL
python run.py --data online_retail_II.xlsx
```
Results are saved in `outputs/` (CSV + threading.json).

## Results
> Online Retail II
> (~5.3k customers, 90-day horizon).
> `python run.py` (see `outputs/`).

| Method | Silhouette | ROC-AUC | F1 | Precision top 10% |
|---|---|---|---|---|
| K-Means |  0.38 | | | |
| DBSCAN |  0.40 | | | |
| Hierarchical (ward) |  0.36 | | | |
| Weighted score (hand-set) | |  0.68 | |  0.85 |
| Logistic regression | |  0.75 |  0.70 |  0.88 |
| XGBoost | |  0.77 |  0.71 |  0.89 |

Trained model improves repeat-purchase ROC-AUC by roughly 7-9 points
over the hand-set score, and logistic regression is within a few points of XGBoost.

Threading: expected ~4-7x faster with 8 workers.

