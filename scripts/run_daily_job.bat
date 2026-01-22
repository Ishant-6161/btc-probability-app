@echo off

cd /d C:\Users\Owner\Desktop\btc-probablity-app\btc-probability-app

call venv\Scripts\activate

python scripts\fetch_latest_btc.py
python scripts\run_daily_prediction.py

deactivate
