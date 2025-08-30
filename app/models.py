
from .database import db, now_utc
from sqlalchemy import Enum, JSON, UniqueConstraint, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

class Role(enum.Enum):
    USER = "user"
    ADMIN = "admin"

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum(Role), default=Role.USER, nullable=False)
    fee_pct = db.Column(db.Float, nullable=False, default=0.10)  # override per user
    order_size = db.Column(db.Float, nullable=False, default=0.0)  # USDT notional
    created_at = db.Column(db.DateTime, default=now_utc)

    accounts = relationship("ExchangeAccount", back_populates="user", cascade="all,delete-orphan")
    orders = relationship("Order", back_populates="user")
    positions = relationship("Position", back_populates="user")
    balances = relationship("UserBalance", back_populates="user")

class ExchangeAccount(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, ForeignKey('user.id'), nullable=False)
    exchange = db.Column(db.String(50), nullable=False)  # binance, okx, bybit, bitget
    api_key = db.Column(db.String(255), nullable=False)
    api_secret = db.Column(db.String(255), nullable=False)
    api_password = db.Column(db.String(255))  # some exchanges require passphrase
    sandbox = db.Column(db.Boolean, default=True)
    meta = db.Column(JSON)  # additional flags

    user = relationship("User", back_populates="accounts")
    __table_args__ = (UniqueConstraint('user_id','exchange', name='uniq_user_exchange'), )

class UserBalance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, ForeignKey('user.id'), nullable=False)
    currency = db.Column(db.String(20), default="USDT")
    balance = db.Column(db.Float, default=0.0)  # tracked usable balance for strategy
    created_at = db.Column(db.DateTime, default=now_utc)
    updated_at = db.Column(db.DateTime, default=now_utc, onupdate=now_utc)

    user = relationship("User", back_populates="balances")

class FundingSnapshot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    symbol = db.Column(db.String(50), nullable=False)
    exchange = db.Column(db.String(50), nullable=False)
    rate = db.Column(db.Float, nullable=False)  # funding rate (per 8h or per period)
    timestamp = db.Column(db.DateTime, default=now_utc, index=True)

class OrderSide(enum.Enum):
    BUY = "buy"
    SELL = "sell"

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, ForeignKey('user.id'), nullable=False)
    exchange = db.Column(db.String(50), nullable=False)
    symbol = db.Column(db.String(50), nullable=False)
    side = db.Column(db.Enum(OrderSide), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    price = db.Column(db.Float)
    order_id = db.Column(db.String(128))
    status = db.Column(db.String(32), default="new")
    created_at = db.Column(db.DateTime, default=now_utc)

    user = relationship("User", back_populates="orders")

class Position(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, ForeignKey('user.id'), nullable=False)
    exchange = db.Column(db.String(50), nullable=False)
    symbol = db.Column(db.String(50), nullable=False)
    spot_qty = db.Column(db.Float, default=0.0)   # positive means long spot
    perp_qty = db.Column(db.Float, default=0.0)   # negative means short perp
    entry_price = db.Column(db.Float, default=0.0)
    opened_at = db.Column(db.DateTime, default=now_utc)
    closed_at = db.Column(db.DateTime)
    pnl = db.Column(db.Float)  # realized PnL in USDT after fees
    status = db.Column(db.String(32), default="open")

    user = relationship("User", back_populates="positions")

class TradeLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    position_id = db.Column(db.Integer, ForeignKey('position.id'))
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=now_utc)
