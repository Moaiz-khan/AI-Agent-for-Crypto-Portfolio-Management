"""Read-only headline sentiment from the original fixed RSS sources."""
import xml.etree.ElementTree as ET
import requests


def fetch_news():
    bullish = ["soar", "surge", "record", "growth", "bull", "etf", "approve", "rally", "jump", "gain"]
    bearish = ["crash", "drop", "ban", "hack", "bear", "lawsuit", "plunge", "loss"]
    for url in ("https://www.coindesk.com/arc/outboundfeeds/rss/", "https://cointelegraph.com/rss", "https://cryptoslate.com/feed/"):
        try:
            response = requests.get(url, headers={"User-Agent": "NeuroChain read-only news reader"}, timeout=3)
            response.raise_for_status()
            if len(response.content) > 500000:
                continue
            root = ET.fromstring(response.content)
            headlines = [(item.findtext("title") or "")[:300] for item in root.findall("./channel/item")[:8]]
            headlines = [title for title in headlines if title]
            if not headlines:
                continue
            score = sum(any(word in title.lower() for word in bullish) - any(word in title.lower() for word in bearish) for title in headlines)
            return {"status": "Live RSS keyword score", "score": score, "headlines": headlines[:3]}
        except (requests.RequestException, ET.ParseError, ValueError):
            continue
    return {"status": "Unavailable", "score": 0, "headlines": ["News feeds unavailable; sentiment uses the statistical forecast only."]}
