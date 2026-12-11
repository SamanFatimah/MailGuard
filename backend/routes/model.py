"""
backend/routes/model.py - Model performance API.

  GET /api/model/metrics   accuracy, precision, recall, F1, confusion matrices
"""

from flask import Blueprint, current_app, jsonify

model = Blueprint("model", __name__, url_prefix="/api/model")


@model.get("/metrics")
def metrics():
    return jsonify(current_app.config["MAILBOX"].metrics())
