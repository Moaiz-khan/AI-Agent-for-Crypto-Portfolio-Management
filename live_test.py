import requests
import time
from datetime import datetime

def get_live_prices():
    url = "https://api.coingecko.com/api/v3/simple/price"
    params = {"ids": "bitcoin,ethereum,solana,cardano", "vs_currencies": "usd"}
    data = requests.get(url, params=params).json()
    
    print("\n LIVE CRYPTO PRICES (updates every 30 seconds)")
    print("═" * 50)
    print(f"Bitcoin   (BTC) → ${data['bitcoin']['usd']:,}")
    print(f"Ethereum  (ETH) → ${data['ethereum']['usd']:,}")
    print(f"Solana    (SOL) → ${data['solana']['usd']:,}")
    print(f"Cardano   (ADA) → ${data['cardano']['usd']:,}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("Press Ctrl+C to stop")

# This is the magic loop
while True:
    get_live_prices()
    time.sleep(30)   # waits exactly 30 seconds