
from ..models import Position, User
from ..database import db
from sqlalchemy import func
from datetime import datetime, timedelta

def user_pnl_ts(user_id: int):
    rows = Position.query.filter_by(user_id=user_id, status='closed').order_by(Position.closed_at.asc()).all()
    ts = []
    cum = 0.0
    for r in rows:
        cum += r.pnl or 0.0
        ts.append({
            "t": r.closed_at.isoformat() if r.closed_at else None,
            "pnl": float(r.pnl or 0.0),
            "cum": float(cum),
        })
    return ts

def admin_overview():
    users = User.query.all()
    total_pnl = db.session.query(func.sum(Position.pnl)).scalar() or 0.0
    open_positions = Position.query.filter_by(status='open').count()
    return {
        "users": [{"id": u.id, "email": u.email, "order_size": u.order_size, "fee_pct": u.fee_pct} for u in users],
        "total_pnl": float(total_pnl),
        "open_positions": open_positions,
    }
