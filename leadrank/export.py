"""Save results to CSV and send them to the Google Apps Script web app."""
import json
import os

import requests


def to_sheets(payload: dict, url: str | None = None) -> str:
    url = url or os.getenv("LEADRANK_SHEETS_URL")
    if not url:
        return "skipped (set LEADRANK_SHEETS_URL to send results to Google Sheets)"
    r = requests.post(url, data=json.dumps(payload, default=str),
                      headers={"Content-Type": "application/json"}, timeout=60)
    r.raise_for_status()
    return r.text
