import datetime
import json
import sys
import zoneinfo
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "market.json"


def to_rows(df):
    return df.fillna("").to_dict(orient="records")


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
        # কিছু না পেলে পুরোনো ডেটা রেখে দেয়, ফাইল মুছে দেয় না
        raise SystemExit("কোনো ডেটা আনা যায়নি: " + "; ".join(errors))

    now = datetime.datetime.now(zoneinfo.ZoneInfo("Asia/Dhaka"))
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
