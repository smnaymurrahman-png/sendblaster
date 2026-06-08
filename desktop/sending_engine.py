"""
The sending engine — runs one campaign.

For each person in the campaign's 100-slice it:
  • personalizes the subject + body (merge fields → that person's details)
  • appends the unsubscribe line (when enabled)
  • skips duplicate email addresses (duplicate protection)
  • waits a short delay between sends

In TEST MODE it does all of the above but DOES NOT actually email anyone —
it reports "would send" for each person. Live SMTP sending is a later step.

Runs on a background thread so the window stays responsive.
"""

import smtplib
import ssl
import time
from email.message import EmailMessage

from PySide6.QtCore import QThread, Signal

import api_client

MERGE_FIELDS = ["full_name", "email", "address", "gender", "phone"]
UNSUBSCRIBE_TEXT = "You may unsubscribe to stop receiving our emails."

# Known providers → (SMTP host, port). Unknown domains fall back to
# smtp.<domain>:587, which many mail hosts use.
SMTP_HOSTS = {
    "gmail.com": ("smtp.gmail.com", 587),
    "googlemail.com": ("smtp.gmail.com", 587),
    "outlook.com": ("smtp-mail.outlook.com", 587),
    "hotmail.com": ("smtp-mail.outlook.com", 587),
    "live.com": ("smtp-mail.outlook.com", 587),
    "office365.com": ("smtp.office365.com", 587),
    "yahoo.com": ("smtp.mail.yahoo.com", 587),
    "zoho.com": ("smtp.zoho.com", 587),
}


def smtp_host_for(email):
    """Best-guess SMTP host + port from the sender's email domain."""
    domain = email.split("@")[-1].strip().lower()
    if domain in SMTP_HOSTS:
        return SMTP_HOSTS[domain]
    return ("smtp." + domain, 587)


def build_message(from_email, to_email, subject, body, is_html, attachment=None):
    """
    Build one EmailMessage (plain or HTML). `attachment`, if given, is a
    (filename, bytes) PDF that gets attached.
    """
    message = EmailMessage()
    message["From"] = from_email
    message["To"] = to_email
    message["Subject"] = subject or "(no subject)"
    if is_html:
        message.set_content("This email requires an HTML-capable mail client.")
        message.add_alternative(body, subtype="html")
    else:
        message.set_content(body)
    if attachment:
        filename, data = attachment
        message.add_attachment(
            data, maintype="application", subtype="pdf", filename=filename
        )
    return message


def send_email(sender_email, sender_password, to_email, subject, body, is_html,
               attachment=None):
    """
    Send one real email via SMTP (STARTTLS). Raises on failure so the caller
    can show the reason. Returns nothing on success.
    """
    host, port = smtp_host_for(sender_email)
    message = build_message(sender_email, to_email, subject, body, is_html, attachment)
    context = ssl.create_default_context()
    with smtplib.SMTP(host, port, timeout=30) as server:
        server.starttls(context=context)
        server.login(sender_email, sender_password)
        server.send_message(message)


def friendly_smtp_error(error):
    """Turn an SMTP exception into plain-language guidance."""
    text = str(error)
    if isinstance(error, smtplib.SMTPAuthenticationError) or "Username and Password not accepted" in text:
        return (
            "The mail server refused the login. For Gmail you must use an "
            "App Password (not your normal password), with 2-step verification on."
        )
    if isinstance(error, smtplib.SMTPConnectError) or "getaddrinfo" in text or "Name or service" in text:
        return "Could not reach the mail server. Check the sender's email/provider."
    return f"Mail server error: {text}"


class TestSendWorker(QThread):
    """Sends ONE real email to a chosen address, to verify a sender works."""

    done = Signal(bool, str)  # (ok, message)

    def __init__(self, token, smtp_account_id, to_email, subject, body, is_html,
                 pdf_filename=None):
        super().__init__()
        self._token = token
        self._id = smtp_account_id
        self._to = to_email
        self._subject = subject
        self._body = body
        self._is_html = is_html
        self._pdf_filename = pdf_filename

    def run(self):
        ok, creds = api_client.get_smtp_credentials(self._token, self._id)
        if not ok:
            self.done.emit(False, creds.get("message", "Could not get the sender's login."))
            return

        attachment = None
        if self._pdf_filename:
            ok, pdf_bytes = api_client.get_email_body_pdf(self._token)
            if ok and pdf_bytes:
                attachment = (self._pdf_filename, pdf_bytes)

        try:
            send_email(
                creds["email"], creds["password"], self._to,
                self._subject, self._body, self._is_html, attachment,
            )
        except Exception as error:  # noqa: BLE001 — surface any SMTP failure plainly
            self.done.emit(False, friendly_smtp_error(error))
            return
        suffix = " (with PDF)" if attachment else ""
        self.done.emit(True, f"Test email sent to {self._to} from {creds['email']}{suffix}.")


def personalize(text, lead):
    """Replace {full_name}, {email}, … with this person's details."""
    if not text:
        return ""
    for field in MERGE_FIELDS:
        value = lead.get(field) or ""
        text = text.replace("{" + field + "}", str(value))
    return text


class SendWorker(QThread):
    # total recipients in this run
    started = Signal(int)
    # one line of progress: (index_1_based, email, status_text)
    progress = Signal(int, str, str)
    # final summary dict: {sent, skipped, failed, test, error}
    finished = Signal(dict)

    def __init__(self, token, campaign, test_mode=True, delay_seconds=None):
        super().__init__()
        self._token = token
        self._campaign = campaign
        self._test = test_mode
        # A real send paces itself; a test run can go fast.
        self._delay = delay_seconds if delay_seconds is not None else (0.04 if test_mode else 2.0)
        self._stop = False

    def stop(self):
        self._stop = True

    def run(self):
        number = self._campaign["number"]
        start = self._campaign["lead_start"]
        end = self._campaign["lead_end"]

        ok, leads_data = api_client.get_leads(self._token)
        if not ok:
            self.finished.emit({"error": leads_data.get("message", "Could not load list.")})
            return
        slice_leads = leads_data.get("leads", [])[start - 1:end]

        ok, body = api_client.get_email_body(self._token)
        if not ok:
            self.finished.emit({"error": body.get("message", "Could not load email body.")})
            return

        subject_t = body.get("subject", "")
        body_t = body.get("body", "")
        include_unsub = bool(body.get("include_unsubscribe", True))
        is_html = body.get("format", "html") == "html"

        # Campaign overrides: its chosen subject line and template (if any).
        if self._campaign.get("subject_line"):
            subject_t = self._campaign["subject_line"]
        tids = self._campaign.get("template_ids") or []
        if tids:
            ok_t, tdata = api_client.get_templates(self._token)
            if ok_t:
                tmap = {t["id"]: t for t in tdata.get("templates", [])}
                tpl = tmap.get(tids[0])  # first template (rotation could come later)
                if tpl:
                    body_t = tpl.get("body", "") or ""
                    is_html = (tpl.get("format", "html") == "html")

        # Fetch the PDF once (live only) so we can attach it to every email.
        attachment = None
        if not self._test and body.get("pdf_filename"):
            ok, pdf_bytes = api_client.get_email_body_pdf(self._token)
            if ok and pdf_bytes:
                attachment = (body["pdf_filename"], pdf_bytes)

        # For a live run, open ONE SMTP connection and log in up front, so an
        # auth problem is caught immediately (not 100 times).
        server = None
        sender_email = None
        daily_remaining = None
        if not self._test:
            ok, creds = api_client.get_smtp_credentials(
                self._token, self._campaign.get("smtp_account_id")
            )
            if not ok:
                self.finished.emit({"error": creds.get("message", "Could not get the sender login.")})
                return
            sender_email = creds["email"]
            daily_remaining = creds.get("remaining")  # how many more this sender may send today
            try:
                host, port = smtp_host_for(sender_email)
                server = smtplib.SMTP(host, port, timeout=30)
                server.starttls(context=ssl.create_default_context())
                server.login(sender_email, creds["password"])
            except Exception as error:  # noqa: BLE001
                self.finished.emit({"error": friendly_smtp_error(error)})
                return

        self.started.emit(len(slice_leads))

        seen = set()
        sent = skipped = failed = 0

        for index, lead in enumerate(slice_leads, start=1):
            if self._stop:
                break

            email = (lead.get("email") or "").strip()

            # Duplicate protection.
            if email.lower() in seen:
                skipped += 1
                self.progress.emit(index, email, "skipped (duplicate)")
                continue
            seen.add(email.lower())

            subject = personalize(subject_t, lead)
            message_body = personalize(body_t, lead)
            if include_unsub:
                message_body += (f"<hr><p>{UNSUBSCRIBE_TEXT}</p>" if is_html
                                 else "\n\n" + UNSUBSCRIBE_TEXT)

            if self._test:
                sent += 1
                self.progress.emit(index, email, "would send ✓")
            else:
                # Respect the sender's daily limit.
                if daily_remaining is not None and sent >= daily_remaining:
                    skipped += 1
                    self.progress.emit(index, email, "skipped (daily limit reached)")
                    continue

                msg = build_message(
                    sender_email, email, subject, message_body, is_html, attachment
                )
                # Try up to 3 times before giving up on this recipient.
                attempt = 0
                while True:
                    attempt += 1
                    try:
                        server.send_message(msg)
                        sent += 1
                        note = "sent ✓" if attempt == 1 else f"sent ✓ (retry {attempt - 1})"
                        self.progress.emit(index, email, note)
                        break
                    except (smtplib.SMTPServerDisconnected, smtplib.SMTPConnectError) as error:
                        # Connection died — stop and report rather than spin.
                        remaining = len(slice_leads) - index
                        self.finished.emit({
                            "sent": sent, "skipped": skipped,
                            "failed": failed + 1 + remaining,
                            "test": False, "error": friendly_smtp_error(error),
                        })
                        return
                    except Exception as error:  # noqa: BLE001 — per-recipient failure
                        if attempt >= 3:
                            failed += 1
                            self.progress.emit(index, email, "failed: " + str(error)[:50])
                            break
                        time.sleep(2)  # brief pause before retrying

            time.sleep(self._delay)

        if server is not None:
            try:
                server.quit()
            except Exception:  # noqa: BLE001
                pass

        api_client.complete_campaign(self._token, number, sent, failed, self._test)
        self.finished.emit(
            {"sent": sent, "skipped": skipped, "failed": failed, "test": self._test}
        )
