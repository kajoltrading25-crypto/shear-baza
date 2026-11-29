from pathlib import Path

import pandas as pd

from strategy import add_features, levels, load, score

ROOT = Path(__file__).resolve().parent
HIST = ROOT / "history"
OUT = ROOT / "output"
MIN_SCORE = 4
MAX_HOLD = 20
COST = 0.005  # আনুমানিক ব্রোকারেজ + কর + স্লিপেজ (ধারণা)


def trade(df, i):
    entry, stop, target = levels(df.iloc[i])
    for j in range(i + 1, min(i + 1 + MAX_HOLD, len(df))):
        bar = df.iloc[j]
        if bar["low"] <= stop:
            return (stop - entry) / entry, "stop"
        if bar["high"] >= target:
            return (target - entry) / entry, "target"
    last = df.iloc[min(i + MAX_HOLD, len(df) - 1)]
    return (last["close"] - entry) / entry, "time"


def main():
    OUT.mkdir(exist_ok=True)
    trades = []
    for f in sorted(HIST.glob("*.csv")):
        df = add_features(load(f)).dropna(subset=["sma50", "rsi", "atr", "vol_avg20"]).reset_index(drop=True)
        i = 0
        while i < len(df) - 2:
            row = df.iloc[i]
            s = score(row)
            if s >= MIN_SCORE:
                ret, why = trade(df, i)
                trades.append({"code": f.stem, "date": row["date"].date(), "score": s,
                               "ret_pct": round(100 * (ret - COST), 2), "exit": why})
                i += MAX_HOLD
            else:
                i += 1
    if not trades:
        print("কোনো সংকেত পাওয়া যায়নি। history ফোল্ডারে ডেটা আছে কি না দেখুন।")
        return
    t = pd.DataFrame(trades)
    t.to_csv(OUT / "trades.csv", index=False)
    wins = (t["ret_pct"] > 0).mean() * 100
    print(f"মোট ট্রেড: {len(t)}")
    print(f"জয়ের হার: {wins:.1f}%")
    print(f"গড় ফল (খরচসহ): {t['ret_pct'].mean():.2f}%")
    print("বের হওয়ার ধরন:")
    print(t["exit"].value_counts().to_string())
    print(f"বিস্তারিত: {OUT / 'trades.csv'}")


if __name__ == "__main__":
    main()
