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
_Fill in from your own run:_

| Method | Silhouette | ROC-AUC | F1 | Precision top 10% |
|---|---|---|---|---|
| | | | | |

Threading: ___ s single-thread vs ___ s with ___ workers (___x faster).

## Google Sheets setup
See the comment at the top of `apps_script/Code.gs`.
