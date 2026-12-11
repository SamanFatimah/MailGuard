"""
gmail/reader.py - Connects to Gmail with IMAP and downloads emails.

Uses Python's built-in imaplib (no extra service needed). Login uses a Gmail
App Password. Emails are read with BODY.PEEK, so they are NOT marked as read.
"""

import imaplib
import re

from gmail.parser import parse_email

PREVIEW_BYTES = 60000      # list view: first 60 KB of each email (skips big attachments)


class MailReader:
    def __init__(self, address, app_password, server="imap.gmail.com"):
        self.address = address
        self.password = app_password.replace(" ", "")   # Gmail shows it as "abcd efgh ..."
        self.server = server
        self.conn = None

    # ---- connection -----------------------------------------------------
    def connect(self):
        if not self.address or not self.password:
            raise ValueError("Email address or app password missing - check the .env file")
        self.conn = imaplib.IMAP4_SSL(self.server, timeout=30)
        self.conn.login(self.address, self.password)
        return self

    def close(self):
        if self.conn:
            try:
                self.conn.logout()
            except Exception:
                pass

    def __enter__(self):
        return self.connect()

    def __exit__(self, *args):
        self.close()

    # ---- reading --------------------------------------------------------
    def select(self, folder):
        status, _ = self.conn.select(f'"{folder}"', readonly=True)
        if status != "OK":
            raise ValueError(f"Folder not found: {folder}")

    def list_uids(self, folder):
        """IDs of all emails in a folder, oldest first (a tiny, fast request)."""
        self.select(folder)
        _, data = self.conn.uid("search", None, "ALL")
        return [u.decode() for u in data[0].split()]

    def fetch_previews(self, folder, uids):
        """Downloads many emails in ONE request. Call list_uids() or select() first."""
        if not uids:
            return []
        _, data = self.conn.uid("fetch", ",".join(uids), f"(UID BODY.PEEK[]<0.{PREVIEW_BYTES}>)")
        emails = []
        for item in data:
            if isinstance(item, tuple):
                uid = re.search(rb"UID (\d+)", item[0])
                if uid:
                    emails.append(parse_email(uid.group(1).decode(), folder, item[1]))
        return emails

    def fetch_full(self, folder, uid):
        """Downloads ONE complete email (when the user opens it)."""
        self.select(folder)
        _, data = self.conn.uid("fetch", uid, "(UID BODY.PEEK[])")
        for item in data:
            if isinstance(item, tuple):
                return parse_email(uid, folder, item[1])
        return None


if __name__ == "__main__":
    # Quick login test:  python -m gmail.reader
    import os
    from dotenv import load_dotenv
    load_dotenv()
    with MailReader(os.getenv("EMAIL_ADDRESS", ""), os.getenv("EMAIL_APP_PASSWORD", "")) as reader:
        uids = reader.list_uids("INBOX")[-5:]
        for m in reader.fetch_previews("INBOX", uids):
            print(m["date"], "|", m["sender"], "|", m["subject"])
