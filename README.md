# Funding Rate Arbitrage Platform

A reference implementation of a **funding-rate arbitrage** platform built with:

- Python + Flask (web UI: user & admin roles)
- CCXT (Binance/OKX/Bybit/Bitget)
- Requests (Coinglass API)
- Pandas (analytics/reporting)
- APScheduler (automated jobs)
- MySQL via SQLAlchemy (persistence)
- Highcharts (real-time charts)

> **Safety**: This code is for educational use. Enable `DRY_RUN=true` to simulate trades. Real trading is risky.

## Features
- Multi-exchange (Binance, OKX, Bybit, Bitget)
- Configurable API keys per user & per exchange
- MySQL persistence (users, accounts, positions, orders, funding snapshots, PnL)
- Historical queries & CSV export
- Manual force close for any open position
- Logging & audit trail
- Roles: **user** (investor) and **admin** (reports/fees mgmt)
- Per-user order size; platform aggregates sizes to place net orders
- Fee charged on profitable close only; admin can adjust fee percent
- Automated job: computes best funding opportunity and executes hedged trade
- Highcharts dashboards (user view vs admin view)
- Handles slippage on exits

## Quickstart

1. **Install dependencies**
```bash
python -m venv .venv && source .venv/bin/activate  # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

2. **Configure environment**
```bash
cp .env.example .env
# edit .env (MySQL URI, Coinglass key, DRY_RUN, etc)
```

3. **Init DB & Admin**
```bash
python manage.py init-db
python manage.py create-admin --email admin@example.com --password admin123
```

4. **Run server**
```bash
python manage.py run
```

5. **Start scheduler (optional; web also starts it)**
```bash
python manage.py scheduler
```

## Notes
- Provide user API keys in **Admin → Users → Accounts**.
- Use test/sandbox keys first. Many exchanges offer testnets.
- Coinglass API: set `COINGLASS_API_KEY` in `.env`.
- To disable real trading, set `DRY_RUN=true`.

## License
MIT