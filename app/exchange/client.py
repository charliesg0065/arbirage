
import ccxt
from flask import current_app

SUPPORTED = {
    "binance": ccxt.binance,
    "okx": ccxt.okx,
    "bybit": ccxt.bybit,
    "bitget": ccxt.bitget,
}

def build(exchange: str, api_key: str, api_secret: str, api_password: str=None, sandbox=True):
    if exchange not in SUPPORTED:
        raise ValueError(f"Unsupported exchange {exchange}")
    klass = SUPPORTED[exchange]
    exchange_kwargs = {
        "apiKey": api_key,
        "secret": api_secret,
        "enableRateLimit": True,
        "options": {}
    }
    if api_password:
        exchange_kwargs["password"] = api_password
    ex = klass(exchange_kwargs)

    # Sandbox flags differ by exchange; try common toggles
    if sandbox:
        if hasattr(ex, 'set_sandbox_mode'):
            ex.set_sandbox_mode(True)
        if exchange == "binance":
            ex.options["defaultType"] = "future"
            ex.urls["api"] = ex.urls["test"]
    return ex
