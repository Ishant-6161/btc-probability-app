import pandas as pd
from binance.client import Client

client = Client()

INTERVAL_MAP = {
    "15m": Client.KLINE_INTERVAL_15MINUTE,
    "1h": Client.KLINE_INTERVAL_1HOUR,
    "4h": Client.KLINE_INTERVAL_4HOUR
}

def get_binance_data(
    symbol="BTCUSDT",
    timeframe="1h",
    limit=200
):
    klines = client.get_klines(
        symbol=symbol,
        interval=INTERVAL_MAP[timeframe],
        limit=limit
    )

    df = pd.DataFrame(klines, columns=[
        "open_time","open","high","low","close","volume",
        "close_time","qav","trades",
        "taker_base","taker_quote","ignore"
    ])

    df["open"] = df["open"].astype(float)
    df["high"] = df["high"].astype(float)
    df["low"] = df["low"].astype(float)
    df["close"] = df["close"].astype(float)
    df["volume"] = df["volume"].astype(float)
    
    df["taker_base"] = df["taker_base"].astype(float)
    df["taker_quote"] = df["taker_quote"].astype(float)


    df.index = pd.to_datetime(df["close_time"], unit="ms")
    return df
