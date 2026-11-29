from pathlib import Path

import pandas as pd

from strategy import add_features, levels, load, score

ROOT = Path(__file__).resolve().parent
HIST = ROOT / "history"
OUT = ROOT / "output"
MIN_SCORE = 4


def main():
    OUT.mkdir(exist_ok=True)
    picks = []
    for f in sorted(HIST.glob("*.csv")):
        df = add_features(load(f)).dropna(subset=["sma50", "rsi", "atr", "vol_avg20"])
        if df.empty:
            continue
        row = df.iloc[-1]
        s = score(row)
        if s >= MIN_SCORE:
            entry, stop, target = levels(row)
            picks.append({"code": f.stem, "score": s, "entry": round(entry, 2),
                          "stop": round(stop, 2), "target": round(target, 2)})
    if not picks:
        print("আজ কোনো সংকেত নেই।")
        return
    p = pd.DataFrame(picks).sort_values("score", ascending=False)
    p.to_csv(OUT / "picks.csv", index=False)
    print(p.to_string(index=False))
    print(f"\nসংরক্ষিত: {OUT / 'picks.csv'}")


if __name__ == "__main__":
    main()
