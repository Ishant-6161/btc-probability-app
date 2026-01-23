import pandas as pd


def build_features(df: pd.DataFrame):
    feats = pd.DataFrame(index=df.index)

    feats["return_1"] = df["close"].pct_change(1)
    feats["return_5"] = df["close"].pct_change(5)
    feats["range"] = (df["high"] - df["low"]) / df["close"]

    ema_20 = df["close"].ewm(span=20).mean()
    ema_50 = df["close"].ewm(span=50).mean()

    feats["ema_ratio"] = ema_20 / ema_50
    feats["ema_20"] = ema_20

    feats["volatility"] = feats["return_1"].rolling(10).std()
    feats["atr"] = (df["high"] - df["low"]).rolling(14).mean()

    feats["vol_ma_ratio"] = df["volume"] / df["volume"].rolling(20).mean()
    feats["vol_change"] = df["volume"].pct_change()

    feats["num_trades"] = df["trades"]
    feats["taker_base_vol"] = df["taker_base"]
    feats["taker_quote_vol"] = df["taker_quote"]

    feats = feats.dropna()

    FEATURE_ORDER = [
        "return_1",
        "return_5",
        "range",
        "ema_ratio",
        "ema_20",
        "volatility",
        "atr",
        "vol_ma_ratio",
        "vol_change",
        "num_trades",
        "taker_base_vol",
        "taker_quote_vol"
    ]

    return feats[FEATURE_ORDER]
