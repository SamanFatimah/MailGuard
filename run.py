"""
run.py - Start the web app.

    python run.py        then open  http://localhost:5000
"""

from backend import config
from backend.server import create_app

if __name__ == "__main__":
    app = create_app()
    print(f"\n  MailGuard is running:  http://localhost:{config.PORT}\n")
    app.run(host=config.HOST, port=config.PORT, threaded=True, debug=False)
