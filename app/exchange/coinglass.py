
import requests
from flask import current_app
from datetime import datetime, timezone

BASE = "https://open-api.coinglass.com/api"

def headers():
    return {"coinglassSecret": current_app.config.get("COINGLASS_API_KEY","")}

def get_funding_rates(symbol="BTC", currency="USDT"):
    """Return a list of dicts: [{exchange, symbol, rate, time}]"""
    # Coinglass provides endpoints like /v1/futures/funding_rate
    # Here we implement a resilient call; if fails, return empty list.
    try:
        url = f"{BASE}/v1/futures/funding_rates?symbol={symbol}"
        r = requests.get(url, headers=headers(), timeout=10)
        if r.status_code != 200:
            return []
        data = r.json().get('data', [])
        out = []
        for item in data:
            ex = item.get('exchangeName','').lower()
            rate = float(item.get('rate',0))
            out.append({
                "exchange": ex,
                "symbol": f"{symbol}/{currency}",
                "rate": rate,
                "time": datetime.now(timezone.utc).isoformat()
            })
        return out
    except Exception:
        return []
