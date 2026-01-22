# =========================================
# SAVE BTC PROBABILISTIC MODEL (FINAL)
# =========================================

import json
import sqlite3
import numpy as np
import pandas as pd
import ta
from xgboost import XGBClassifier

# =========================================
# 1. LOAD DATA FROM SQLITE
# =========================================

DB_PATH = "backend/app/database.db"

conn = sqlite3.connect(DB_PATH)

df = pd.read_sql(
    "SELECT * FROM btc_1d_ohlcv ORDER BY open_time",
    conn
)

conn.close()

print("✅ Data loaded from SQLite:", df.shape)

# =========================================
# 2. FEATURE ENGINEERING
# =========================================

df["return_1"] = np.log(df["close"] / df["close"].shift(1))
df["return_5"] = df["close"].pct_change(5)
df["range"] = (df["high"] - df["low"]) / df["close"]

df["ema_20"] = df["close"].ewm(span=20).mean()
df["ema_50"] = df["close"].ewm(span=50).mean()
df["ema_ratio"] = df["ema_20"] / df["ema_50"]

df["rsi"] = ta.momentum.RSIIndicator(df["close"]).rsi()

df["atr"] = ta.volatility.AverageTrueRange(
    df["high"], df["low"], df["close"]
).average_true_range()

df["volatility"] = df["return_1"].rolling(14).std()
df["vol_change"] = df["volume"].pct_change()
df["vol_ma_ratio"] = df["volume"] / df["volume"].rolling(20).mean()

# =========================================
# 3. TARGET (PROBABILITY OF UP MOVE)
# =========================================

df["target"] = (df["close"].shift(-1) > df["close"]).astype(int)

df = df.dropna()

# =========================================
# 4. FINAL FEATURE SET (NO LEAKAGE)
# =========================================

FEATURES = [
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

X = df[FEATURES]
y = df["target"]

print("✅ Features shape:", X.shape)

# =========================================
# 5. TRAIN PROBABILISTIC XGBOOST
# =========================================

model = XGBClassifier(
    n_estimators=400,
    max_depth=5,
    learning_rate=0.03,
    subsample=0.8,
    colsample_bytree=0.8,
    eval_metric="logloss",
    tree_method="hist",
    random_state=42
)

model.fit(X, y)

print("✅ Model trained")

# =========================================
# 6. SAVE MODEL + METADATA
# =========================================

model.save_model("model/btc_xgb_prob_model.json")

with open("model/features.json", "w") as f:
    json.dump(FEATURES, f, indent=2)

with open("model/metadata.json", "w") as f:
    json.dump(
        {
            "model_type": "XGBoost Classifier",
            "prediction": "Probability BTC goes UP next day",
            "timeframe": "BTC 1D",
            "trained_on": "100% historical data",
            "target": "P(close[t+1] > close[t])"
        },
        f,
        indent=2
    )

print("✅ Model, features, metadata saved successfully")
