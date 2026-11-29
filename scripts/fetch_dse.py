import datetime
import json
import sys
import zoneinfo
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "market.json"
HIST = ROOT / "data" / "history"
KEEP_DAYS = 400


def to_rows(df):
    return df.fillna("").to_dict(orient="records")


def num(v):
    try:
        return float(str(v).replace(",", ""))
    except (TypeError, ValueError):
        return None


def append_history(rows, today):
    """প্রতিদিনের দাম স্টকের আলাদা ফাইলে জমা রাখে (এক দিনে একবার)।"""
    HIST.mkdir(parents=True, exist_ok=True)
    written = 0
    for r in rows:
        sym = str(r.get("symbol", "")).strip()
        if not sym or "/" in sym or "\\" in sym:
            continue
        close = num(r.get("close")) or num(r.get("ltp"))
        if not close:
            continue
        path = HIST / f"{sym}.json"
        data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
        if data and data[-1]["date"] == today:
            continue
        data.append({
            "date": today,
            "open": num(r.get("open")) or close,
            "high": num(r.get("high")) or close,
            "low": num(r.get("low")) or close,
            "close": close,
            "volume": num(r.get("volume")) or 0,
        })
        path.write_text(json.dumps(data[-KEEP_DAYS:], ensure_ascii=False), encoding="utf-8")
        written += 1
    return written


def main():
    from bdshare import get_last_trade_price_data, get_market_inf  # unofficial DSE client

    stocks, indices, errors = [], [], []
    try:
        stocks = to_rows(get_last_trade_price_data())
    except Exception as e:
        errors.append(f"স্টকের দাম: {e}")
    try:
        indices = to_rows(get_market_inf())
    except Exception as e:
        errors.append(f"সূচক: {e}")

    if not stocks and not indices:
        raise SystemExit("কোনো ডেটা আনা যায়নি: " + "; ".join(errors))

    now = datetime.datetime.now(zoneinfo.ZoneInfo("Asia/Dhaka"))
    today = now.strftime("%Y-%m-%d")
    if stocks:
        n = append_history(stocks, today)
        print(f"ইতিহাসে নতুন দিন: {n}টি শেয়ার")

    payload = {
        "status": "live-ish",
        "updated_at": now.strftime("%Y-%m-%d %H:%M:%S") + " (ঢাকা সময়)",
        "source": "dsebd.org via bdshare (unofficial, may be delayed)",
        "delayed": True,
        "stocks": stocks,
        "indices": indices,
        "errors": errors,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, ensure_ascii=False, default=str, indent=1), encoding="utf-8")
    print(f"স্টক: {len(stocks)}, সূচক: {len(indices)}")
    for e in errors:
        print("সতর্কতা:", e, file=sys.stderr)


if __name__ == "__main__":
    main()
