
from flask import Flask
from .config import load_config
from .database import db, init_db
from .auth import login_manager
from .scheduler import start_scheduler
from .views import bp as views_bp
from .admin import bp as admin_bp
from .services.logging_middleware import register_logging

def create_app():
    app = Flask(__name__, template_folder='templates', static_folder='static')
    load_config(app)
    register_logging(app)
    db.init_app(app)

    with app.app_context():
        init_db()

    login_manager.init_app(app)

    app.register_blueprint(views_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")

    # Start scheduler in web process (can be disabled by env flag if you prefer separate worker)
    if app.config.get("START_SCHEDULER", True):
        start_scheduler(app)

    return app
