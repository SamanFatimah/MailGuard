"""
gmail/watcher.py - Watches Gmail in the BACKGROUND, like a mail app.

A background thread stays logged in and every few seconds asks Gmail
"any new emails?". Only NEW emails are downloaded and classified, so the
web page never has to wait for Gmail.
"""

import threading
import time

from gmail.reader import MailReader

CHECK_EVERY = 5     # seconds between checks for new mail
BATCH = 25          # emails downloaded per request


class MailWatcher:
    def __init__(self, address, password, server, folders, detector, initial=50):
        self.address, self.password, self.server = address, password, server
        self.folders = list(folders)
        self.spam_folders = set(self.folders[1:])   # everything except the inbox
        self.detector = detector
        self.initial = initial                      # recent emails to load at start

        self.emails = {}                 # id number -> email + AI result
        self.lock = threading.Lock()
        self.ready = False               # True once the first load is finished
        self.error = None
        self._next_id = 0
        self._seen = {f: set() for f in self.folders}
        self._older = {f: [] for f in self.folders}  # older emails not loaded yet
        self._more_requests = []

        threading.Thread(target=self._run, daemon=True).start()

    # ---- used by the backend --------------------------------------------
    def new_since(self, last_id):
        with self.lock:
            return [e for i, e in self.emails.items() if i > last_id]

    def get(self, email_id):
        return self.emails.get(email_id)

    def load_more(self, n=50):
        self._more_requests.append(n)

    def older_count(self):
        return sum(len(v) for v in self._older.values())

    # ---- background thread ----------------------------------------------
    def _run(self):
        while True:
            try:
                with MailReader(self.address, self.password, self.server) as reader:
                    self.error = None
                    while True:
                        for folder in self.folders:
                            self._check_folder(reader, folder)
                        while self._more_requests:
                            n = self._more_requests.pop(0)
                            for folder in self.folders:
                                self._load_older(reader, folder, n)
                        self.ready = True
                        time.sleep(CHECK_EVERY)
            except Exception as e:                  # wrong password / connection lost
                self.error = str(e)
                time.sleep(10)                      # then reconnect

    def _check_folder(self, reader, folder):
        uids = reader.list_uids(folder)
        new = [u for u in uids if u not in self._seen[folder]]
        if not new:
            return
        if not self._seen[folder]:                  # first time: only the latest few
            self._older[folder] = new[:-self.initial]
            new = new[-self.initial:]
        self._seen[folder].update(uids)
        self._download(reader, folder, new)

    def _load_older(self, reader, folder, n):
        older = self._older[folder]
        if older:
            batch, self._older[folder] = older[-n:], older[:-n]
            reader.select(folder)
            self._download(reader, folder, batch)

    def _download(self, reader, folder, uids):
        uids = list(reversed(uids))                 # newest first
        for i in range(0, len(uids), BATCH):
            for mail in reader.fetch_previews(folder, uids[i:i + BATCH]):
                # The AI only gets the subject + body - never the folder name
                result = self.detector.predict(mail["subject"] + "\n" + mail["body"])
                with self.lock:
                    self._next_id += 1
                    self.emails[self._next_id] = {
                        **mail, **result,
                        "id": self._next_id,
                        "gmail_spam": folder in self.spam_folders,
                    }
