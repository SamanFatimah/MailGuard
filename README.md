# MailGuard - AI Spam Email Detector

Connects to Gmail, reads every incoming email, cleans the text with two
**search algorithms (BFS + DFS)** and classifies it with **Naive Bayes
(classification)** and **Logistic Regression (regression)**.

## Project structure

```
spam_detector/
├── run.py                  Start the web app
├── train.py                Train the AI models
├── requirements.txt
├── .env.example            Gmail settings (copy to .env)
│
├── ai/                     THE AI PART
│   ├── dictionary.py       Word list (goal test for BFS and DFS)
│   ├── bfs_decoder.py      BFS:  fr33 -> free
│   ├── dfs_splitter.py     DFS:  clickhere -> click here
│   ├── text_cleaner.py     Cleaning pipeline (uses BFS + DFS)
│   ├── dataset.py          Loads the Kaggle CSV
│   ├── trainer.py          TF-IDF, trains + evaluates Naive Bayes and Logistic Regression
│   └── detector.py         Classifies one email with the trained models
│
├── gmail/                  CONNECTING TO GMAIL
│   ├── reader.py           Logs in with IMAP and downloads emails
│   ├── parser.py           Turns a raw email into sender, subject, text, HTML
│   └── watcher.py          Background thread: checks for new mail every 5 s
│
├── backend/                FLASK WEB SERVER
│   ├── config.py           Settings from .env
│   ├── server.py           Creates the app
│   ├── routes/
│   │   ├── emails.py       /api/emails ...
│   │   ├── model.py        /api/model/metrics
│   │   └── pages.py        Serves the frontend
│   └── services/
│       └── mailbox_service.py   Connects the AI + Gmail for the API
│
├── frontend/               WEB INTERFACE
│   ├── index.html
│   ├── css/                One file per part of the screen
│   ├── js/                 main.js, email-list.js, reader.js, report.js, ...
│   └── img/
│
├── data/                   Put the Kaggle emails.csv here
└── models/                 Trained models (created by train.py)
```

## How it works

```
Gmail --> gmail/watcher.py --> ai/detector.py --> backend (Flask API) --> frontend
             new emails         BFS + DFS clean        JSON               inbox page
                                TF-IDF
                                Naive Bayes + Logistic Regression
```

## Setup

1. `pip install -r requirements.txt`
2. Download the Kaggle dataset and save it as `data/emails.csv` (see `data/README.md`).
3. `python train.py`
4. Copy `.env.example` to `.env` and fill in your Gmail address and App Password.
5. `python run.py` and open http://localhost:5000

## Try the parts on their own (useful in the viva)

```
python -m ai.bfs_decoder      BFS step by step
python -m ai.dfs_splitter     DFS step by step, including backtracking
python -m ai.text_cleaner     the full cleaning pipeline
python -m gmail.reader        test the Gmail login (prints 5 emails)
```
