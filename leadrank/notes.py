"""Write short sales notes for top customers with an LLM, single-thread vs ThreadPoolExecutor."""
import os
import time
from concurrent.futures import ThreadPoolExecutor


def _prompt(row) -> str:
    return (f"Customer segment: {row['segment']}. Last purchase {row['recency']} days ago, "
            f"{row['frequency']} orders, total spend {row['spend']:.0f}. "
            f"Chance of buying again in 90 days: {row['buy_chance']:.0%}. "
            "Write one short, practical next step for the sales team (max 25 words).")


def _llm_note(row) -> str:
    from openai import OpenAI
    client = OpenAI()
    r = client.chat.completions.create(
        model=os.getenv("LEADRANK_MODEL", "gpt-4o-mini"),
        messages=[{"role": "user", "content": _prompt(row)}], max_tokens=60)
    return r.choices[0].message.content.strip()


def generate_notes(top_rows, workers: int = 8):
    """Returns (notes, timing). Timing is only measured when a real API key is set."""
    rows = [r for _, r in top_rows.iterrows()]
    if not os.getenv("OPENAI_API_KEY"):
        notes = [f"Rule-based: {r['segment']} customer - follow up within a week." for r in rows]
        return notes, None

    t0 = time.perf_counter()
    single = [_llm_note(r) for r in rows]
    t_single = time.perf_counter() - t0

    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        threaded = list(pool.map(_llm_note, rows))
    t_threaded = time.perf_counter() - t0

    timing = {"rows": len(rows), "single_thread_s": round(t_single, 2),
              "threaded_s": round(t_threaded, 2), "workers": workers,
              "speedup": round(t_single / t_threaded, 2)}
    return threaded, timing
