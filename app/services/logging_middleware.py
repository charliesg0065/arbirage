
import logging
from flask import request

def register_logging(app):
    handler = logging.StreamHandler()
    handler.setLevel(logging.INFO)
    app.logger.setLevel(logging.INFO)
    app.logger.addHandler(handler)

    @app.before_request
    def _log_request():
        app.logger.info("REQ %s %s", request.method, request.path)
