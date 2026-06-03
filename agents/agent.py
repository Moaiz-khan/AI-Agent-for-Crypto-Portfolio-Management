import sys
import os

# Adds the project root to the system path
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(ROOT_DIR)

# Now import the ensemble
from ml.finrl.task2_ensemble import get_ensemble_signal

from utils import fetch_data, predict_and_vol

import time
import json
import os
import requests
import pandas as pd
import numpy as np
import argparse
from dotenv import load_dotenv
from prophet import Prophet
from web3 import Web3

# --- FINRL TASK-2 IMPORTS ---
from ml.finrl.task2_ensemble import get_ensemble_signal 

# -----------------------------
# CONFIG & LOAD ENV
# -----------------------------
load_dotenv()
API_KEY = os.getenv('COINGECKO_API_KEY')
COINS = {"bitcoin": "BTC", "ethereum": "ETH", "solana": "SOL", "cardano": "ADA", "ripple": "XRP"}
DATASET_FILES = {cid: f"datasets/{cid}_historical.csv" for cid in COINS}

# -----------------------------
# HELPERS (RESTORED)
# -----------------------------
def add_api_key(params):
    if API_KEY:
        params["x_cg_demo_api_key"] = API_KEY
    return params

# -----------------------------
# FETCH DATA (RESTORED)
# -----------------------------
def fetch_data(mode):
    """Fetches real-time or historical close prices for the portfolio."""
    if mode == "live":
        try:
            url = "https://api.coingecko.com/api/v3/simple/price"
            params = add_api_key({
                "ids": ",".join(COINS.keys()),
                "vs_currencies": "usd",
            })
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            # Returns a dictionary of coin_id: price
            return {cid: data[cid]["usd"] for cid in COINS}
        except Exception as e:
            print(f"⚠️ Live price fetch failed: {e}. Using safety fallback.")
            return {cid: 100.0 for cid in COINS}
    else:
        # Standard fallback for dataset/backtest mode
        prices = {}
        for cid in COINS:
            try:
                # Assuming DATASET_FILES is defined in your config
                df = pd.read_csv(DATASET_FILES[cid])
                prices[cid] = float(df.iloc[-1]["Close"])
            except:
                prices[cid] = 100.0
        return prices
    
# -----------------------------
# PREDICTION ENGINE (RESTORED)
# -----------------------------
def predict_and_vol(coin_id, mode):
    """Generates Prophet forecasts and volatility metrics for the dashboard."""
    try:
        # 1. Fetch History
        if mode == "live":
            url = f"https://api.coingecko.com/api/v3/coins/{coin_id}/market_chart"
            params = add_api_key({"vs_currency": "usd", "days": 90})
            data = requests.get(url, params=params, timeout=10).json()
            df = pd.DataFrame(data["prices"], columns=["timestamp", "price"])
            df["ds"] = pd.to_datetime(df["timestamp"], unit="ms")
            df["y"] = df["price"]
        else:
            df_full = pd.read_csv(DATASET_FILES[coin_id])
            df = df_full.tail(90).rename(columns={"Date": "ds", "Close": "y"})
            df["ds"] = pd.to_datetime(df["ds"])

        # 2. Calculate Volatility & RSI (Required for your Error Matrix)
        returns = df["y"].pct_change().dropna()
        volatility = returns.std()
        
        # 3. Prophet Model Fitting (Macro Engine)
        m = Prophet(daily_seasonality=True, changepoint_prior_scale=0.05)
        m.fit(df[["ds", "y"]])
        future = m.make_future_dataframe(periods=7)
        forecast = m.predict(future)
        last_pred = forecast.iloc[-1]

        # 4. Uncertainty/Confidence Score
        uncertainty = (last_pred["yhat_upper"] - last_pred["yhat_lower"]) / last_pred["yhat"]
        confidence_score = max(0, 100 - (uncertainty * 100))

        return {
            "final_pred": last_pred["yhat"],
            "volatility": volatility,
            "confidence_score": confidence_score,
            "predictions": forecast.tail(7) # Used for the 7-day trajectory chart
        }
    except Exception as e:
        print(f"❌ Forecasting Error for {coin_id}: {e}")
        return {"final_pred": 0, "volatility": 0.01, "confidence_score": 0, "predictions": pd.DataFrame()}

# -----------------------------
# DUAL-ENGINE OPTIMIZER
# -----------------------------
def optimize_and_signals(current_prices, mode):
    coin_data = {cid: predict_and_vol(cid, mode) for cid in COINS}
    
    # Task-2 FinRL Signal for Bitcoin
    btc_npy = "datasets/BTC_1sec_input.npy"
    finrl_sig, finrl_conf = "Hold", 0.5
    if os.path.exists(btc_npy):
        finrl_sig, finrl_conf = get_ensemble_signal(btc_npy)

    signals = {}
    confidences = {}
    
    for cid in COINS:
        change = (coin_data[cid]["final_pred"] - current_prices[cid]) / current_prices[cid]
        prophet_sig = "Buy" if change > 0.05 else "Sell" if change < -0.05 else "Hold"
        
        if cid == "bitcoin":
            # Merger Logic
            if prophet_sig == finrl_sig:
                final_sig = prophet_sig
                final_conf = (coin_data[cid]['confidence_score'] + (finrl_conf * 100)) / 2
            elif finrl_sig != "Hold":
                final_sig = finrl_sig
                final_conf = finrl_conf * 100
            else:
                final_sig = prophet_sig
                final_conf = coin_data[cid]['confidence_score']
        else:
            final_sig = prophet_sig
            final_conf = coin_data[cid]['confidence_score']

        signals[cid] = final_sig
        confidences[cid] = f"{final_conf:.0f}%"

    # Risk-Adjusted Weights
    risk_adjusted = {cid: max((coin_data[cid]["final_pred"] - current_prices[cid])/current_prices[cid], 0) / coin_data[cid]["volatility"] for cid in COINS}
    total_ra = sum(risk_adjusted.values())
    weights = {cid: round(risk_adjusted[cid]/total_ra, 2) if total_ra > 0 else 0.2 for cid in COINS}

    return {"weights": weights, "signals": signals, "confidences": confidences}

# -----------------------------
# BLOCKCHAIN & MAIN
# -----------------------------
def log_decision(decision):
    # (Restore your Web3 log logic here)
    print("Decision logged locally:", decision)

def main(mode="live"):
    while True:
        prices = fetch_data(mode)
        decision = optimize_and_signals(prices, mode)
        log_decision(decision)
        # Save for app.py
        with open("latest_decision.json", "w") as f:
            json.dump(decision, f)
        if mode == "dataset": break
        time.sleep(300)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", default="live")
    main(parser.parse_args().mode)