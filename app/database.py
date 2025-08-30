
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func, text
from datetime import datetime

db = SQLAlchemy()

def now_utc():
    return datetime.utcnow()

def init_db():
    from . import models  # noqa: F401
    db.create_all()
