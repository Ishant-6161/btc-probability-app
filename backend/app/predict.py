import json
from pathlib import Path
from xgboost import XGBClassifier
import pandas as pd

# Paths
BASE_DIR = Path(__file__).parent
MODEL_PATH = BASE_DIR.parent.parent / "model" / "btc_xgb_prob_model.json"
FEATURES_PATH = BASE_DIR.parent.parent / "model" / "features.json"

# Load model
model = XGBClassifier()
model.load_model(MODEL_PATH)

# Load features
with open(FEATURES_PATH) as f:
    FEATURES = json.load(f)

def predict_probability(feature_row: dict):
    """
    feature_row: dict with feature_name -> value
    """
    X = pd.DataFrame([feature_row], columns=FEATURES)
    proba = model.predict_proba(X)[0]

    return {
        "prob_down": float(proba[0]),
        "prob_up": float(proba[1])
    }
