# =========================================
# LOAD BTC 1D DATA INTO SQLITE (ONE TIME)
# =========================================

import pandas as pd
import sqlite3

# -----------------------------------------
# 1. LOAD DATA FROM BINANCE (CSV SOURCE)
# -----------------------------------------

BASE_URL = "https://data.binance.vision/data/spot/monthly/klines/BTCUSDT/1d/"
dfs = []

for year in range(2017, 2026):
    for month in range(1, 13):
        file_name = f"BTCUSDT-1d-{year}-{month:02d}.zip"
        url = BASE_URL + file_name

        try:
            df_m = pd.read_csv(
                url,
                compression="zip",
                header=None,
                names=[
                    "open_time","open","high","low","close","volume",
                    "close_time","qav","num_trades",
                    "taker_base_vol","taker_quote_vol","ignore"
                ]
            )
            dfs.append(df_m)
            print(f"✅ Loaded {file_name}")
        except Exception:
            pass

df = pd.concat(dfs, ignore_index=True)

# -----------------------------------------
# 2. CLEAN & FORMAT
# -----------------------------------------

df["open_time"] = pd.to_datetime(df["open_time"] // 1000, unit="ms")

float_cols = [
    "open","high","low","close","volume",
    "qav","taker_base_vol","taker_quote_vol"
]

df[float_cols] = df[float_cols].astype(float)

df = df.sort_values("open_time").reset_index(drop=True)

print("✅ Final BTC rows:", len(df))

# -----------------------------------------
# 3. SAVE TO SQLITE
# -----------------------------------------

conn = sqlite3.connect("backend/app/database.db")

df.to_sql(
    "btc_1d_ohlcv",
    conn,
    if_exists="replace",
    index=False
)

conn.close()

print("✅ BTC data saved to SQLite table: btc_1d_ohlcv")
