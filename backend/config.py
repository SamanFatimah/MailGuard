"""
backend/config.py - All settings in one place (read from the .env file).
"""

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

# Gmail
EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS", "")
EMAIL_APP_PASSWORD = os.getenv("EMAIL_APP_PASSWORD", "")
IMAP_SERVER = os.getenv("IMAP_SERVER", "imap.gmail.com")
SPAM_FOLDER = os.getenv("SPAM_FOLDER", "[Gmail]/Spam")
FOLDERS = ["INBOX", SPAM_FOLDER]
INITIAL_EMAILS = int(os.getenv("INITIAL_EMAILS", "50"))     # per folder, at start

# Paths
MODELS_DIR = ROOT / "models"
FRONTEND_DIR = ROOT / "frontend"

# Web server
HOST = "127.0.0.1"
PORT = int(os.getenv("PORT", "5000"))
