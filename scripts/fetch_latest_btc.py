# =========================================
# FETCH LATEST BTC 1D CANDLE → SQLITE
# =========================================

import requests
import pandas as pd
import sqlite3
from datetime import datetime

# -----------------------------------------
# 1. BINANCE API CONFIG
# -----------------------------------------

URL = "https://api.binance.com/api/v3/klines"
PARAMS = {
    "symbol": "BTCUSDT",
    "interval": "1d",
    "limit": 2  # last closed candle
}

# -----------------------------------------
# 2. FETCH DATA
# -----------------------------------------

resp = requests.get(URL, params=PARAMS)
resp.raise_for_status()

data = resp.json()

# Take the last CLOSED candle
k = data[-2]

columns = [
    "open_time","open","high","low","close","volume",
    "close_time","qav","num_trades",
    "taker_base_vol","taker_quote_vol","ignore"
]

df = pd.DataFrame([k], columns=columns)

# -----------------------------------------
# 3. FORMAT
# -----------------------------------------

df["open_time"] = pd.to_datetime(df["open_time"], unit="ms")

float_cols = [
    "open","high","low","close","volume",
    "qav","taker_base_vol","taker_quote_vol"
]

df[float_cols] = df[float_cols].astype(float)
df["num_trades"] = df["num_trades"].astype(int)

# -----------------------------------------
# 4. SAVE TO SQLITE (NO DUPLICATES)
# -----------------------------------------

conn = sqlite3.connect("backend/app/database.db")

existing = pd.read_sql(
    "SELECT open_time FROM btc_1d_ohlcv ORDER BY open_time DESC LIMIT 1",
    conn
)

if not existing.empty and df["open_time"].iloc[0] <= pd.to_datetime(existing["open_time"].iloc[0]):
    print("ℹ️ No new candle yet. DB already up to date.")
else:
    df.to_sql(
        "btc_1d_ohlcv",
        conn,
        if_exists="append",
        index=False
    )
    print("✅ New BTC candle saved:", df["open_time"].iloc[0].date())

conn.close()
