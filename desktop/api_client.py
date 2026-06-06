"""
Talks to the server brain over HTTPS/HTTP.

Right now it only knows how to log in. Later phases add upload, compose,
and send calls here too. Keeping all server talk in one file means there is
one place to look when something about the connection changes.
"""

import requests

from config import SERVER_URL


def login(email, password, code):
    """
    Try the 3-factor login against POST /api/login.

    Returns a tuple (ok, data):
      - ok is True  -> data has 'token' and 'user'
      - ok is False -> data has 'message' (a plain-English reason)
    """
    try:
        response = requests.post(
            f"{SERVER_URL}/api/login",
            json={"email": email, "password": password, "code": code},
            headers={"Accept": "application/json"},
            timeout=10,
        )
    except requests.exceptions.RequestException:
        return False, {"message": "Could not reach the server. Is it running?"}

    try:
        data = response.json()
    except ValueError:
        data = {}

    if response.status_code == 200:
        return True, data

    # Laravel returns field errors under 'errors'; surface the first one so
    # the person sees a clear reason (wrong code, wrong password, etc.).
    if isinstance(data.get("errors"), dict) and data["errors"]:
        first_field = next(iter(data["errors"].values()))
        message = first_field[0] if first_field else "Login failed."
        return False, {"message": message}

    return False, {"message": data.get("message", "Login failed.")}
