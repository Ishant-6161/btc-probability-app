from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
import numpy as np

from app.binance_data import get_binance_data
from app.features import build_features
from app.model import load_model

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load model once
model = load_model()


@app.get("/api/predictions")
def get_predictions(
    tf: str = Query("1h", enum=["15m", "1h", "4h"])
):
    # Fetch market data
    df = get_binance_data(timeframe=tf, limit=200)

    # Build ML features
    X = build_features(df)

    # Align price data with features
    df_used = df.loc[X.index]

    # Model probability output
    probs = model.predict_proba(X)[:, 1]

    # ✅ FIXED cumulative returns
    cum_returns = np.cumsum(probs - np.mean(probs))

    return {
        "timeframe": tf,
        "last_prediction": float(probs[-1]),
        "confidence": float(np.std(probs)),
        "dates": df_used.index.astype(str).tolist(),

        # OHLC (used by frontend line chart)
        "ohlc": df_used[["open", "high", "low", "close"]]
        .to_dict(orient="records"),

        "cumulative_returns": cum_returns.tolist()
    }


@app.get("/api/features")
def get_features(
    tf: str = Query("1h", enum=["15m", "1h", "4h"])
):
    df = get_binance_data(timeframe=tf, limit=200)
    X = build_features(df)

    return {
        "timeframe": tf,
        "features": X.iloc[-1].to_dict()
    }
