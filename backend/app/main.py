from fastapi import FastAPI
from datetime import date

from .predict import predict_probability
from .db import get_connection

app = FastAPI(title="BTC Probability API")

from fastapi import FastAPI
import sqlite3

app = FastAPI()

@app.get("/predict/latest")
def get_latest_prediction():
    conn = sqlite3.connect("backend/app/database.db")
    cursor = conn.cursor()

    row = cursor.execute("""
        SELECT date, probability, bias, created_at
        FROM predictions
        ORDER BY date DESC
        LIMIT 1
    """).fetchone()

    conn.close()

    if row is None:
        return {"error": "No prediction available"}

    return {
        "date": row[0],
        "probability": row[1],
        "bias": row[2],
        "created_at": row[3]
    }

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.get("/predict/latest")
def predict_latest():
    dummy_features = {
        "return_1": 0.001,
        "return_5": 0.003,
        "range": 0.02,
        "ema_ratio": 1.01,
        "ema_20": 42000,
        "volatility": 0.015,
        "atr": 1200,
        "vol_ma_ratio": 1.2,
        "vol_change": 0.05,
        "num_trades": 350000,
        "taker_base_vol": 15000,
        "taker_quote_vol": 630000000
    }

    probs = predict_probability(dummy_features)

    bias = (
        "Bullish" if probs["prob_up"] > 0.6 else
        "Bearish" if probs["prob_up"] < 0.4 else
        "Neutral"
    )

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO predictions (date, prob_up, prob_down, bias)
        VALUES (?, ?, ?, ?)
    """, (
        str(date.today()),
        probs["prob_up"],
        probs["prob_down"],
        bias
    ))

    conn.commit()
    conn.close()

    return {
        "date": str(date.today()),
        "prob_up": probs["prob_up"],
        "prob_down": probs["prob_down"],
        "bias": bias
    }
