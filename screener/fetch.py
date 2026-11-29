import datetime as dt
import sys
from pathlib import Path

from bdshare import get_basic_hist_data

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "history"
YEARS = 2


def main():
    OUT.mkdir(exist_ok=True)
    codes = [
        line.strip().upper()
        for line in (ROOT / "codes.txt").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    end = dt.date.today()
    start = end - dt.timedelta(days=365 * YEARS)
    for code in codes:
        try:
            df = get_basic_hist_data(start.isoformat(), end.isoformat(), code)
            if df is None or len(df) == 0:
                raise ValueError("কোনো ডেটা নেই")
            df = df.reset_index()
            df.columns = [str(c).strip().lower() for c in df.columns]
            if "date" not in df.columns:
                raise ValueError(f"date কলাম নেই, পাওয়া গেছে: {list(df.columns)}")
            df.to_csv(OUT / f"{code}.csv", index=False)
            print(f"{code}: {len(df)} সারি সংরক্ষিত")
        except Exception as e:
            print(f"{code}: ব্যর্থ — {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
