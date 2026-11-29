"""
দুই বছরের ইতিহাস আনে data/history ফোল্ডারে স্থানীয় করে।
এটি আপনার কম্পিউটারে চালাতে হবে (GitHub সার্ভার DSE সাইটের ইতিহাস পায় না)।

ব্যবহার (রুট ফোল্ডার থেকে): python scripts/backfill.py
"""
import datetime as dt
import json
import sys
import time
from pathlib import Path

try:
    from bdshare import get_basic_hist_data as get_hist
except ImportError:
    from bdshare import get_basic_historical_data as get_hist

ROOT = Path(__file__).resolve().parent.parent
MARKET = ROOT / "data" / "market.json"
DST = ROOT / "data" / "history"
YEARS = 2
KEEP = 400
PAUSE_SECONDS = 0.5


def symbols():
    d = json.loads(MARKET.read_text(encoding="utf-8"))
    out = set()
    for r in d.get("stocks", []):
        s = str(r.get("symbol", "")).strip()
        if s and "/" not in s and "\\" not in s:
            out.add(s)
    return sorted(out)


def num(x):
    try:
        v = float(str(x).replace(",", ""))
        return None if v != v else v
    except (TypeError, ValueError):
        return None


def to_rows(df):
    df = df.reset_index()
    df.columns = [str(c).strip().lower() for c in df.columns]
    if "date" not in df.columns:
        raise ValueError(f"date কলাম নেই, পাওয়া গেছে: {list(df.columns)}")
    rows = {}
    for _, r in df.iterrows():
        close = num(r.get("close"))
        if close is None:
            continue
        date = dt.datetime.fromisoformat(str(r["date"])[:10]).strftime("%Y-%m-%d") if "T" in str(r["date"]) or "-" in str(r["date"])[:5] else str(r["date"])[:10]
        rows[date] = {
            "date": date,
            "open": num(r.get("open")) or close,
            "high": num(r.get("high")) or close,
            "low": num(r.get("low")) or close,
            "close": close,
            "volume": num(r.get("volume")) or 0,
        }
    return rows


def main():
    end = dt.date.today()
    start = end - dt.timedelta(days=365 * YEARS)
    DST.mkdir(parents=True, exist_ok=True)
    ok = fail = 0
    for sym in symbols():
        try:
            new = to_rows(get_hist(start.isoformat(), end.isoformat(), sym))
            path = DST / f"{sym}.json"
            old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
            merged = dict(new)
            merged.update({r["date"]: r for r in old})  # আগের দিনের ডেটা অগ্রাধিকার পাবে
            out = [merged[k] for k in sorted(merged)][-KEEP:]
            path.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
            ok += 1
            print(f"{sym}: {len(out)} দিন")
        except Exception as e:
            fail += 1
            print(f"{sym}: ব্যর্থ — {e}", file=sys.stderr)
        time.sleep(PAUSE_SECONDS)
    print(f"সফল: {ok}, ব্যর্থ: {fail}")


if __name__ == "__main__":
    main()
