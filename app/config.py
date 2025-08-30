
import os
from dotenv import load_dotenv

def load_config(app):
    load_dotenv()
    app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET', 'dev-secret')
    app.config['DEBUG'] = os.getenv('FLASK_DEBUG', 'true').lower() == 'true'
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
    app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {"pool_pre_ping": True}
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['DRY_RUN'] = os.getenv('DRY_RUN', 'true').lower() == 'true'
    app.config['DEFAULT_SYMBOL'] = os.getenv('DEFAULT_SYMBOL', 'BTC/USDT')
    app.config['SLIPPAGE_BPS'] = int(os.getenv('SLIPPAGE_BPS', '10'))
    app.config['COINGLASS_API_KEY'] = os.getenv('COINGLASS_API_KEY', '')
    app.config['SCHEDULE_CRON'] = os.getenv('SCHEDULE_CRON', '*/15 * * * *')
    app.config['DEFAULT_FEE_PCT'] = float(os.getenv('DEFAULT_FEE_PCT', '0.1'))
    app.config['START_SCHEDULER'] = True
