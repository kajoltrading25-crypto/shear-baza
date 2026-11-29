"""
DSE ডেটা সংগ্রহ করে data/market.json লেখে।
ব্যবহার: python scripts/fetch_dse.py
"""
import datetime
import json
import zoneinfo
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "market.json"


def main():
    from bdshare import get_market_inf  # unofficial DSE client

    df = get_market_inf()
    rows = df.fillna("").to_dict(orient="records")

    now = datetime.datetime.now(zoneinfo.ZoneInfo("Asia/Dhaka"))
    payload = {
        "status": "live-ish",
        "updated_at": now.strftime("%Y-%m-%d %H:%M:%S") + " (ঢাকা সময়)",
        "source": "dsebd.org via bdshare (unofficial, may be delayed)",
        "delayed": True,
        "stocks": rows,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, ensure_ascii=False, default=str, indent=1), encoding="utf-8")
    print(f"লেখা হয়েছে: {len(rows)}টি সারি")


if __name__ == "__main__":
    main()
