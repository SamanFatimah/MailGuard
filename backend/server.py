"""
backend/server.py - Creates the Flask app and connects all the routes.
"""

from flask import Flask

from backend import config
from backend.routes.emails import emails
from backend.routes.model import model
from backend.routes.pages import pages
from backend.services.mailbox_service import MailboxService


def create_app():
    if not (config.MODELS_DIR / "metrics.json").exists():
        raise SystemExit("Models not found. Run  python train.py  first.")

    app = Flask(__name__, static_folder=None)
    app.config["MAILBOX"] = MailboxService()     # starts watching Gmail

    app.register_blueprint(emails)
    app.register_blueprint(model)
    app.register_blueprint(pages)               # last: it serves any other file
    return app
