"""
backend/routes/pages.py - Serves the frontend (HTML, CSS, JS).
"""

from flask import Blueprint, send_from_directory

from backend import config

pages = Blueprint("pages", __name__)


@pages.get("/")
def index():
    return send_from_directory(config.FRONTEND_DIR, "index.html")


@pages.get("/<path:filename>")
def static_files(filename):
    return send_from_directory(config.FRONTEND_DIR, filename)
