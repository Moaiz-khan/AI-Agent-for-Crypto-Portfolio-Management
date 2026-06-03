import requests

def fetch_live_prices(coins):
    url = f"https://api.coingecko.com/api/v3/simple/price?ids={','.join(coins)}&vs_currencies=usd"
    response = requests.get(url)
    return response.json()  # e.g., {'bitcoin': {'usd': 50000}}