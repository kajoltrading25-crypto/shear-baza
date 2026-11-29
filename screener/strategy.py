import pandas as pd


def load(path):
    df = pd.read_csv(path)
    df.columns = [str(c).strip().lower() for c in df.columns]
    need = ["date", "high", "low", "close", "volume"]
    missing = [c for c in need if c not in df.columns]
    if missing:
        raise SystemExit(f"{path.name}: এই কলামগুলো নেই: {missing}. পাওয়া গেছে: {list(df.columns)}")
    df["date"] = pd.to_datetime(df["date"], dayfirst=True, errors="coerce")
    for c in ["high", "low", "close", "volume"]:
        df[c] = pd.to_numeric(df[c].astype(str).str.replace(",", ""), errors="coerce")
    return df.dropna(subset=["date", "close", "high", "low"]).sort_values("date").reset_index(drop=True)


def add_features(df):
    c, h, l, v = df["close"], df["high"], df["low"], df["volume"]
    df["sma20"] = c.rolling(20).mean()
    df["sma50"] = c.rolling(50).mean()
    d = c.diff()
    up = d.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    df["rsi"] = 100 - 100 / (1 + up / dn.replace(0, float("nan")))
    df["macd"] = c.ewm(span=12, adjust=False).mean() - c.ewm(span=26, adjust=False).mean()
    df["macd_sig"] = df["macd"].ewm(span=9, adjust=False).mean()
    pc = c.shift()
    tr = pd.concat([h - l, (h - pc).abs(), (l - pc).abs()], axis=1).max(axis=1)
    df["atr"] = tr.ewm(alpha=1 / 14, adjust=False).mean()
    df["vol_avg20"] = v.rolling(20).mean()
    return df


def score(row):
    pts = 0
    if row["close"] > row["sma20"]:
        pts += 1
    if row["sma20"] > row["sma50"]:
        pts += 1
    if 40 <= row["rsi"] <= 65:
        pts += 1
    if row["macd"] > row["macd_sig"]:
        pts += 1
    if row["volume"] > 1.5 * row["vol_avg20"]:
        pts += 1
    return pts


def levels(row, stop_mult=2.0, target_mult=3.0):
    entry = row["close"]
    return entry, entry - stop_mult * row["atr"], entry + target_mult * row["atr"]
