"""Compatibility wrapper for read-only CoinGecko prices."""
import requests


def fetch_live_prices(coins):
    response = requests.get("https://api.coingecko.com/api/v3/simple/price",
                            params={"ids": ",".join(coins), "vs_currencies": "usd"}, timeout=8)
    response.raise_for_status()
    return response.json()
