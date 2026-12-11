"""
backend/routes/emails.py - Email API used by the frontend.

  GET  /api/emails?since=<id>   only the emails the page doesn't have yet
  GET  /api/emails/<id>         one full email + its AI analysis
  POST /api/emails/load-more    load older emails from Gmail
"""

from flask import Blueprint, current_app, jsonify, request

emails = Blueprint("emails", __name__, url_prefix="/api/emails")


def service():
    return current_app.config["MAILBOX"]


@emails.get("")
def list_new():
    since = request.args.get("since", 0, type=int)
    return jsonify(service().new_emails(since))


@emails.get("/<int:email_id>")
def detail(email_id):
    data = service().email_detail(email_id)
    if data is None:
        return jsonify(error="Email not found"), 404
    return jsonify(data)


@emails.post("/load-more")
def load_more():
    service().load_more()
    return jsonify(ok=True)
