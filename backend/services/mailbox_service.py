"""
backend/services/mailbox_service.py - The logic behind the email API.

Connects the AI (SpamDetector) and Gmail (MailWatcher), and turns emails
into the JSON the frontend needs.
"""

import json
from email.utils import parseaddr

from ai.detector import SpamDetector
from backend import config
from gmail.reader import MailReader
from gmail.watcher import MailWatcher


class MailboxService:
    def __init__(self):
        self.detector = SpamDetector(config.MODELS_DIR)
        self.watcher = None
        self._full = {}                  # id -> complete email (downloaded on open)
        if config.EMAIL_ADDRESS and config.EMAIL_APP_PASSWORD:
            self.watcher = MailWatcher(config.EMAIL_ADDRESS, config.EMAIL_APP_PASSWORD,
                                       config.IMAP_SERVER, config.FOLDERS,
                                       self.detector, config.INITIAL_EMAILS)

    # ---- list -------------------------------------------------------------
    def new_emails(self, since):
        if self.watcher is None:
            return {"emails": [], "ready": False, "account": "",
                    "error": "Add EMAIL_ADDRESS and EMAIL_APP_PASSWORD to the .env file, then restart."}
        return {
            "emails": [self._summary(e) for e in self.watcher.new_since(since)],
            "ready": self.watcher.ready,
            "error": self.watcher.error,
            "account": config.EMAIL_ADDRESS,
            "older": self.watcher.older_count(),
        }

    def load_more(self):
        if self.watcher:
            self.watcher.load_more(50)

    # ---- one email ----------------------------------------------------------
    def email_detail(self, email_id):
        e = self.watcher.get(email_id) if self.watcher else None
        if e is None:
            return None
        full = self._full_message(e)
        return {
            **self._summary(e),
            "html": full.get("html", ""),
            "text": full.get("body", ""),
            "naive_bayes": round(e["naive_bayes"], 3),
            "logistic_regression": round(e["logistic_regression"], 3),
            "steps": [{"algorithm": a, "before": b, "after": c} for a, b, c in e["steps"]],
            "spam_words": e["spam_words"],
        }

    def _full_message(self, e):
        """The list only has the first 60 KB - download the whole email once."""
        if e["id"] not in self._full:
            try:
                with MailReader(config.EMAIL_ADDRESS, config.EMAIL_APP_PASSWORD,
                                config.IMAP_SERVER) as reader:
                    self._full[e["id"]] = reader.fetch_full(e["folder"], e["uid"]) or e
            except Exception:
                return e
        return self._full[e["id"]]

    @staticmethod
    def _summary(e):
        name, address = parseaddr(e["sender"])
        return {
            "id": e["id"],
            "name": name or address or e["sender"],
            "address": address,
            "subject": e["subject"],
            "snippet": e["snippet"],
            "date": e["date"],
            "ts": e["ts"],
            "is_spam": bool(e["is_spam"]),
            "confidence": round(e["confidence"], 3),
            "gmail_spam": e["gmail_spam"],
        }

    # ---- model report -----------------------------------------------------
    @staticmethod
    def metrics():
        return json.loads((config.MODELS_DIR / "metrics.json").read_text())
