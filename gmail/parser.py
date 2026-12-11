"""
gmail/parser.py - Turns a raw email (bytes from Gmail) into a simple dict.
"""

import email
import re
from email.header import decode_header, make_header
from email.utils import parsedate_to_datetime


def decode(value):
    """Decodes headers like =?UTF-8?B?...?= into normal text."""
    try:
        return str(make_header(decode_header(value or "")))
    except Exception:
        return value or ""


def get_parts(msg):
    """Returns (plain_text, html) of an email. Attachments are skipped."""
    plain, html = "", ""
    for part in (msg.walk() if msg.is_multipart() else [msg]):
        if part.get_content_disposition() == "attachment":
            continue
        ctype = part.get_content_type()
        if ctype not in ("text/plain", "text/html"):
            continue
        try:
            payload = part.get_payload(decode=True)
        except Exception:
            continue
        if payload is None:
            continue
        text = payload.decode(part.get_content_charset() or "utf-8", errors="ignore")
        if ctype == "text/plain" and not plain:
            plain = text
        elif ctype == "text/html" and not html:
            html = text
    return plain, html


def html_to_text(html):
    html = re.sub(r"(?is)<(script|style|head).*?</\1>", " ", html)
    html = re.sub(r"<[^>]+>", " ", html)
    html = html.replace("&nbsp;", " ")
    return re.sub(r"\s+", " ", html).strip()


def parse_email(uid, folder, raw):
    msg = email.message_from_bytes(raw)
    try:
        dt = parsedate_to_datetime(msg.get("Date"))
        ts, date = dt.timestamp(), dt.strftime("%d %b %Y, %H:%M")
    except Exception:
        ts, date = 0, ""
    plain, html = get_parts(msg)
    text = plain if plain.strip() else html_to_text(html)
    return {
        "uid": uid,
        "folder": folder,
        "sender": decode(msg.get("From")),
        "subject": decode(msg.get("Subject")) or "(no subject)",
        "date": date,
        "ts": ts,
        "body": text,          # plain text  -> read by the AI
        "html": html,          # original    -> shown on screen
        "snippet": re.sub(r"\s+", " ", text)[:140],
    }
