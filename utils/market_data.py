"""Validated read-only market data with an explicitly labeled synthetic fallback."""
from datetime import datetime, timezone
import os
import numpy as np
import pandas as pd
import requests

COINS = {"bitcoin": "BTC", "ethereum": "ETH", "solana": "SOL", "cardano": "ADA", "ripple": "XRP"}
BASE_PRICES = {"bitcoin": 65000., "ethereum": 3200., "solana": 140., "cardano": .45, "ripple": .6}


def demo_market(reason="Demo mode selected"):
    histories = {}
    dates = pd.date_range(end=pd.Timestamp.now(tz="UTC").normalize().tz_localize(None), periods=120, freq="D")
    for index, coin in enumerate(COINS):
        rng = np.random.default_rng(2026 + index)
        changes = rng.normal(.0005 + index*.00005, .012 + index*.002, len(dates))
        prices = BASE_PRICES[coin] * np.exp(np.cumsum(changes))
        histories[coin] = pd.DataFrame({"timestamp": dates, "price": prices})
    return {"source": "simulated", "reason": reason,
            "as_of": datetime.now(timezone.utc).isoformat(), "histories": histories,
            "prices": {coin: float(frame.price.iloc[-1]) for coin, frame in histories.items()}}


def fetch_market(mode="Demo", api_key=None):
    if mode != "Live read-only":
        return demo_market()
    headers = {"Accept": "application/json"}
    if api_key:
        headers["x-cg-demo-api-key"] = api_key
    try:
        response = requests.get("https://api.coingecko.com/api/v3/simple/price",
            params={"ids": ",".join(COINS), "vs_currencies": "usd"}, headers=headers, timeout=8)
        response.raise_for_status()
        quotes = response.json()
        prices = {coin: float(quotes[coin]["usd"]) for coin in COINS}
        if any(not np.isfinite(value) or value <= 0 for value in prices.values()):
            raise ValueError("Invalid quote")
        histories = {}
        for coin in COINS:
            response = requests.get(f"https://api.coingecko.com/api/v3/coins/{coin}/market_chart",
                params={"vs_currency": "usd", "days": 90, "interval": "daily"}, headers=headers, timeout=8)
            response.raise_for_status()
            frame = pd.DataFrame(response.json()["prices"], columns=["timestamp", "price"])
            frame["timestamp"] = pd.to_datetime(frame.timestamp, unit="ms", utc=True).dt.tz_localize(None)
            frame["price"] = pd.to_numeric(frame.price)
            frame = frame.set_index("timestamp").resample("D").last().dropna().reset_index()
            if len(frame) < 45 or not np.isfinite(frame.price).all() or (frame.price <= 0).any():
                raise ValueError("Invalid history")
            histories[coin] = frame
        return {"source": "live", "reason": "CoinGecko read-only market data",
                "as_of": datetime.now(timezone.utc).isoformat(), "histories": histories, "prices": prices}
    except (requests.RequestException, ValueError, TypeError, KeyError, OverflowError):
        # Do not expose exception strings that may contain credentials or URLs.
        # Fall back as one unit: never combine synthetic histories and live prices.
        return demo_market("Live provider unavailable or returned invalid data; all assets use simulated data")
