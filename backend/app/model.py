import xgboost as xgb
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
MODEL_PATH = BASE_DIR / "model" / "btc_xgb_prob_model.json"

def load_model():
    model = xgb.XGBClassifier()
    model.load_model(str(MODEL_PATH))
    return model
