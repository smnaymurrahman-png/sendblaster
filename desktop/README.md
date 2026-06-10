# SendBlaster Desktop App

The "worker" program team members install on their own Windows/Linux
computers. They log in here and (in later phases) upload sender accounts and
lists, write messages, and send campaigns. It talks to the server brain over
HTTPS — it never sends email by going around the server's rules.

- **Language:** Python
- **GUI toolkit:** PySide6 (Qt)
- **Phase:** 3 — app shell (login + device + layout)

## How to run it (on this Mac)

From inside the `desktop/` folder:

```bash
# 1. Activate the project sandbox (only needed once per terminal session)
source .venv/bin/activate

# 2. Start the app
python main.py
```

A window titled "SendBlaster — Desktop App" should open. Close it to quit.

## Setting it up fresh (e.g. a new computer)

```bash
# Create the sandbox with Python 3.12
python3.12 -m venv .venv

# Activate it
source .venv/bin/activate        # macOS/Linux
# .venv\Scripts\activate         # Windows

# Install the exact packages this app needs
pip install -r requirements.txt
```

## Where things are

- `main.py` — the app's starting point (right now: just a window)
- `requirements.txt` — the exact Python packages to install
- `.venv/` — the local sandbox of installed packages (not committed to Git)

## What's built so far

- **Step 1 ✅** — A blank window opens, proving Python + PySide6 work.
- Next: the login screen (email + password + today's access code), talking
  to the server's `/api/login`.
