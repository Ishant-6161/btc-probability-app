from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# --------------------
# CORS (IMPORTANT)
# --------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow frontend access
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------------
# TEST API ENDPOINT
# --------------------
@app.get("/api/predictions")
def get_predictions():
    return {
        "last_prediction": 64250.5,
        "confidence": 0.927,
        "return_24h": 3.15,
        "dates": ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
        "cumulative_returns": [5, 12, 18, 35, 42, 55],
        "real_prices": [42000, 46000, 48000, 45000, 52000, 50000],
        "predicted_prices": [43000, 47000, 46000, 48000, 54000, 52000]
    }
