# =========================================
# RUN DAILY BTC PROBABILITY PREDICTION
# =========================================

import json
import sqlite3
import numpy as np
import pandas as pd
import ta
from xgboost import XGBClassifier
from datetime import datetime

# -----------------------------------------
# 1. LOAD MODEL + FEATURES
# -----------------------------------------

MODEL_PATH = "model/btc_xgb_prob_model.json"
FEATURES_PATH = "model/features.json"

model = XGBClassifier()
model.load_model(MODEL_PATH)

with open(FEATURES_PATH) as f:
    FEATURES = json.load(f)

print("✅ Model and features loaded")

# -----------------------------------------
# 2. LOAD DATA FROM SQLITE
# -----------------------------------------

conn = sqlite3.connect("backend/app/database.db")

df = pd.read_sql(
    "SELECT * FROM btc_1d_ohlcv ORDER BY open_time",
    conn
)

# -----------------------------------------
# 3. FEATURE ENGINEERING (SAME AS TRAINING)
# -----------------------------------------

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

df = df.dropna()

# -----------------------------------------
# 4. PREDICT PROBABILITY
# -----------------------------------------

# Enforce correct feature order and names
X_latest = pd.DataFrame(
    [df.iloc[-1][FEATURES].values],
    columns=FEATURES
)


prob_up = float(model.predict_proba(X_latest)[0][1])

if prob_up > 0.65:
    bias = "Bullish"
elif prob_up < 0.35:
    bias = "Bearish"
else:
    bias = "Neutral"

print(f"📈 Prob UP tomorrow: {prob_up:.2%}")
print("Market Bias:", bias)

# -----------------------------------------
# 5. SAVE PREDICTION TO SQLITE
# -----------------------------------------

conn.execute("""
CREATE TABLE IF NOT EXISTS predictions (
    date TEXT PRIMARY KEY,
    probability REAL,
    bias TEXT,
    created_at TEXT
)
""")

today = datetime.utcnow().date().isoformat()

conn.execute("""
INSERT OR REPLACE INTO predictions (date, probability, bias, created_at)
VALUES (?, ?, ?, ?)
""", (
    today,
    prob_up,
    bias,
    datetime.utcnow().isoformat()
))

conn.commit()
conn.close()

print("✅ Prediction saved to SQLite")
