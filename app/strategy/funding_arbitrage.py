
from flask import current_app
from ..database import db
from ..models import User, Role, FundingSnapshot, Position, TradeLog, UserBalance
from ..exchange.coinglass import get_funding_rates
from ..services.orders import open_delta_neutral, try_close_position_batch
from datetime import datetime

def run_cycle():
    symbol = current_app.config.get('DEFAULT_SYMBOL', 'BTC/USDT')
    # 1) Pull funding rates (Coinglass)
    rates = get_funding_rates(symbol.split('/')[0], symbol.split('/')[1])
    if not rates:
        current_app.logger.warning("No rates from Coinglass.")
        return
    # Persist snapshots
    for r in rates:
        snap = FundingSnapshot(symbol=r['symbol'], exchange=r['exchange'], rate=r['rate'])
        db.session.add(snap)
    db.session.flush()

    # 2) Aggregate users' order sizes
    active_users = User.query.filter(User.order_size > 0).all()
    total_notional = sum(u.order_size for u in active_users)
    if total_notional <= 0:
        current_app.logger.info("No user order size configured.")
        return

    # 3) Pick best exchange (max positive rate)
    best = max(rates, key=lambda x: x['rate'])
    ex = best['exchange']
    rate = best['rate']
    current_app.logger.info(f"Best funding {ex} {symbol} rate={rate:.6f} with notional={total_notional}")

    # Threshold to act (avoid churn)
    if rate <= 0.0001:  # 1 bp
        current_app.logger.info("Funding too low; skip.")
        return

    # 4) Open/scale delta-neutral position for each user on chosen exchange
    for u in active_users:
        open_delta_neutral(user=u, exchange=ex, symbol=symbol, notional=u.order_size)

    # 5) Attempt close for stale/older positions (real systems track windows)
    try_close_position_batch()
