"""Read-only analysis agent CLI. It never signs transactions or executes orders."""
import argparse
import json
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from utils.market_data import COINS, fetch_market, demo_market
from ml.analytics import forecast_asset, allocate

_market = None


def fetch_data(mode="demo"):
    global _market
    if mode == "dataset":
        import pandas as pd
        files = {coin: ROOT_DIR / "datasets" / f"{coin}_historical.csv" for coin in COINS}
        if all(path.is_file() for path in files.values()):
            histories = {}
            for coin, path in files.items():
                frame = pd.read_csv(path).rename(columns={"Date": "timestamp", "Close": "price"})
                frame["timestamp"] = pd.to_datetime(frame.timestamp)
                histories[coin] = frame[["timestamp", "price"]].tail(120)
            _market = {"source": "historical", "reason": "Owner-provided daily CSV datasets", "histories": histories,
                       "prices": {coin: float(frame.price.iloc[-1]) for coin, frame in histories.items()}}
        else:
            _market = demo_market("Daily CSV datasets are missing; using simulated data")
    else:
        _market = fetch_market("Live read-only" if mode == "live" else "Demo")
    return _market["prices"]


def predict_and_vol(coin_id, mode="demo"):
    if _market is None:
        fetch_data(mode)
    return forecast_asset(_market["histories"][coin_id])


def optimize_and_signals(current_prices, mode="demo"):
    forecasts = {coin: predict_and_vol(coin, mode) for coin in COINS}
    weights, signals, _ = allocate(current_prices, forecasts, .005)
    return {"data_source": _market["source"], "reason": _market["reason"], "executed": False,
            "weights": weights, "signals": signals,
            "interval_scores": {coin: forecasts[coin]["confidence_score"] for coin in COINS}}


def log_decision(decision):
    print(json.dumps(decision, indent=2))


def main(mode="demo", watch=False):
    while True:
        prices = fetch_data(mode)
        decision = optimize_and_signals(prices, mode)
        log_decision(decision)
        (ROOT_DIR / "latest_decision.json").write_text(json.dumps(decision, indent=2), encoding="utf-8")
        if not watch:
            return decision
        time.sleep(300)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Read-only crypto analysis; no order or transaction execution")
    parser.add_argument("--mode", choices=["demo", "live", "dataset"], default="demo")
    parser.add_argument("--watch", action="store_true", help="Repeat read-only analysis every 5 minutes")
    args = parser.parse_args()
    main(args.mode, args.watch)
