
from flask import current_app
from ..database import db
from ..models import User, ExchangeAccount, Position, Order, OrderSide, TradeLog
from ..exchange.client import build as build_exchange
from datetime import datetime

def _ex_for_user(u: User, exchange: str):
    acc = ExchangeAccount.query.filter_by(user_id=u.id, exchange=exchange).first()
    if not acc:
        raise RuntimeError(f"No account for {u.email} on {exchange}")
    return build_exchange(exchange, acc.api_key, acc.api_secret, acc.api_password, acc.sandbox)

def open_delta_neutral(user: User, exchange: str, symbol: str, notional: float):
    """Buy spot, short perp (market)."""
    dry = current_app.config['DRY_RUN']
    ex = _ex_for_user(user, exchange)
    price = 0.0
    try:
        ticker = ex.fetch_ticker(symbol)
        price = float(ticker['last'])
    except Exception:
        price = 0.0

    qty = notional / max(price, 1.0)

    pos = Position(user_id=user.id, exchange=exchange, symbol=symbol, spot_qty=qty, perp_qty=-qty, entry_price=price, status='open')
    db.session.add(pos)
    db.session.flush()

    # Record pseudo-orders
    db.session.add(Order(user_id=user.id, exchange=exchange, symbol=symbol, side=OrderSide.BUY, amount=qty, price=price, status='filled'))
    db.session.add(Order(user_id=user.id, exchange=exchange, symbol=symbol, side=OrderSide.SELL, amount=qty, price=price, status='filled'))

    db.session.add(TradeLog(position_id=pos.id, message=f"Opened DN on {exchange} {symbol} qty={qty:.6f} @ {price:.2f} DRY={dry}"))
    db.session.commit()
    return pos.id

def manual_close_position(position_id: int):
    pos = Position.query.get(position_id)
    if not pos or pos.status != 'open':
        return False, "Position not open or not found"
    _close_position(pos)
    return True, "Close triggered"

def try_close_position_batch():
    # Close oldest positions first as placeholder
    q = Position.query.filter_by(status='open').order_by(Position.opened_at.asc()).limit(5)
    for pos in q:
        _close_position(pos)

def _close_position(pos: Position):
    slippage_bps = int(current_app.config.get('SLIPPAGE_BPS', 10))
    dry = current_app.config['DRY_RUN']

    # Use last price
    price = pos.entry_price or 0.0
    exit_price = price * (1 - slippage_bps / 10000.0)

    # PnL approximation: funding premium ignored here; real impl should include earned funding
    gross = (exit_price - pos.entry_price) * pos.spot_qty - (exit_price - pos.entry_price) * pos.perp_qty
    # As a placeholder, treat gross as near 0 delta-neutral; we model funding as +0.02% of notional
    funding_est = 0.0002 * pos.entry_price * abs(pos.perp_qty)
    gross += funding_est

    # Fee only on profit
    user = User.query.get(pos.user_id)
    fee = user.fee_pct * gross if gross > 0 else 0.0
    pnl = gross - fee

    pos.pnl = pnl
    pos.status = 'closed'
    pos.closed_at = datetime.utcnow()

    db.session.add(TradeLog(position_id=pos.id, message=f"Closed DN exit_price={exit_price:.2f} gross={gross:.4f} fee={fee:.4f} pnl={pnl:.4f} DRY={dry}"))
    db.session.commit()
