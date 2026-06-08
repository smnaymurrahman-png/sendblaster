"""
Talks to the server brain over HTTPS/HTTP.

Right now it only knows how to log in. Later phases add upload, compose,
and send calls here too. Keeping all server talk in one file means there is
one place to look when something about the connection changes.
"""

import os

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


def _auth_headers(token):
    return {"Accept": "application/json", "Authorization": f"Bearer {token}"}


def _request(method, path, token, json_body=None):
    """Shared helper for logged-in calls. Returns (ok, data)."""
    try:
        response = requests.request(
            method,
            f"{SERVER_URL}{path}",
            json=json_body,
            headers=_auth_headers(token),
            timeout=15,
        )
    except requests.exceptions.RequestException:
        return False, {"message": "Could not reach the server. Is it running?"}

    try:
        data = response.json()
    except ValueError:
        data = {}

    if response.status_code in (200, 201):
        return True, data

    if isinstance(data.get("errors"), dict) and data["errors"]:
        first_field = next(iter(data["errors"].values()))
        message = first_field[0] if first_field else "Request failed."
        return False, {"message": message}

    return False, {"message": data.get("message", "Something went wrong.")}


def get_smtp(token):
    """List today's sender accounts. Returns (ok, data) with data['accounts']."""
    return _request("GET", "/api/smtp", token)


def upload_smtp(token, accounts):
    """
    Add sender accounts from a file (adds to the list, skips duplicates,
    up to 10). `accounts` is a list of {'email': ..., 'password': ...} dicts.
    """
    return _request("POST", "/api/smtp", token, {"accounts": accounts})


def add_smtp(token, email, password):
    """Add one sender account typed in by hand."""
    return _request("POST", "/api/smtp/add", token, {"email": email, "password": password})


def remove_smtp(token, account_id):
    """Remove one sender account by id."""
    return _request("DELETE", f"/api/smtp/{account_id}", token)


def get_smtp_credentials(token, account_id):
    """Fetch one sender's email + password (owner only) for live sending."""
    return _request("GET", f"/api/smtp/{account_id}/credentials", token)


def clear_smtp(token):
    """Remove all sender accounts."""
    return _request("DELETE", "/api/smtp", token)


def get_leads(token):
    """List today's recipients. Returns (ok, data) with data['leads']."""
    return _request("GET", "/api/leads", token)


def upload_leads(token, leads):
    """
    Save a fresh recipient list (replaces today's list).
    `leads` is a list of dicts with full_name/email/address/gender/phone.
    """
    return _request("POST", "/api/leads", token, {"leads": leads})


def get_profile(token):
    """Load the user's profile (name, email, role)."""
    return _request("GET", "/api/profile", token)


def update_profile(token, name, email):
    """Update profile name + email."""
    return _request("PUT", "/api/profile", token, {"name": name, "email": email})


def change_password(token, current, new):
    """Change the password (requires the current one)."""
    return _request("PUT", "/api/profile/password", token, {
        "current_password": current,
        "new_password": new,
        "new_password_confirmation": new,
    })


def get_dashboard(token):
    """Load the home dashboard snapshot. Returns (ok, data)."""
    return _request("GET", "/api/dashboard", token)


def get_history(token):
    """Load campaign history (totals + completed runs)."""
    return _request("GET", "/api/history", token)


def get_campaigns(token):
    """Load today's campaign slots + senders. Returns (ok, data)."""
    return _request("GET", "/api/campaigns", token)


def create_campaign(token, fields):
    """Create a campaign. fields: email_limit, lead_start, smtp_account_id,
    subject_id, template_ids, scheduled_at."""
    return _request("POST", "/api/campaigns", token, fields)


def update_campaign(token, campaign_id, fields):
    """Edit a campaign."""
    return _request("PUT", f"/api/campaigns/{campaign_id}", token, fields)


def delete_campaign(token, campaign_id):
    """Delete a campaign."""
    return _request("DELETE", f"/api/campaigns/{campaign_id}", token)


def complete_campaign(token, number, sent_count, failed_count, test):
    """Record a campaign run's outcome (test or live)."""
    return _request(
        "POST", f"/api/campaigns/{number}/complete", token,
        {"sent_count": sent_count, "failed_count": failed_count, "test": bool(test)},
    )


def get_templates(token):
    """List saved templates. Returns (ok, data) with data['templates']."""
    return _request("GET", "/api/templates", token)


def save_template(token, fields, template_id=None):
    """Create (no id) or update (with id) a template {name, format, body}."""
    if template_id:
        return _request("PUT", f"/api/templates/{template_id}", token, fields)
    return _request("POST", "/api/templates", token, fields)


def delete_template(token, template_id):
    """Delete a template."""
    return _request("DELETE", f"/api/templates/{template_id}", token)


def get_subjects(token):
    """List saved subjects. Returns (ok, data) with data['subjects']."""
    return _request("GET", "/api/subjects", token)


def create_subject(token, name, line):
    """Create a subject (server assigns the SUB-### code)."""
    return _request("POST", "/api/subjects", token, {"name": name, "line": line})


def delete_subject(token, subject_id):
    """Delete a subject."""
    return _request("DELETE", f"/api/subjects/{subject_id}", token)


def get_email_body(token):
    """Load the saved email draft. Returns (ok, data)."""
    return _request("GET", "/api/email-body", token)


def get_email_body_pdf(token):
    """Download the saved PDF attachment. Returns (ok, bytes)."""
    try:
        response = requests.get(
            f"{SERVER_URL}/api/email-body/pdf",
            headers=_auth_headers(token),
            timeout=30,
        )
    except requests.exceptions.RequestException:
        return False, None
    if response.status_code == 200:
        return True, response.content
    return False, None


def save_email_body(token, fields, pdf_path=None, remove_pdf=False):
    """
    Save the email draft. `fields` has subject, body, format,
    include_unsubscribe. Optionally attach a PDF (pdf_path) or detach the
    current one (remove_pdf=True). Sent as multipart so the file can ride along.
    """
    data = {
        "subject": fields.get("subject", ""),
        "body": fields.get("body", ""),
        "format": fields.get("format", "html"),
        "include_unsubscribe": "1" if fields.get("include_unsubscribe") else "0",
    }
    if remove_pdf:
        data["remove_pdf"] = "1"

    handle = None
    files = None
    try:
        if pdf_path:
            handle = open(pdf_path, "rb")
            files = {"pdf": (os.path.basename(pdf_path), handle, "application/pdf")}
        try:
            response = requests.post(
                f"{SERVER_URL}/api/email-body",
                data=data,
                files=files,
                headers=_auth_headers(token),
                timeout=30,
            )
        except requests.exceptions.RequestException:
            return False, {"message": "Could not reach the server. Is it running?"}
    finally:
        if handle:
            handle.close()

    try:
        payload = response.json()
    except ValueError:
        payload = {}

    if response.status_code == 200:
        return True, payload
    if isinstance(payload.get("errors"), dict) and payload["errors"]:
        first = next(iter(payload["errors"].values()))
        return False, {"message": first[0] if first else "Save failed."}
    return False, {"message": payload.get("message", "Save failed.")}
