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

import time

from PySide6.QtCore import QThread, Signal

import api_client

MERGE_FIELDS = ["full_name", "email", "address", "gender", "phone"]
UNSUBSCRIBE_TEXT = "You may unsubscribe to stop receiving our emails."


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

    def __init__(self, token, campaign, test_mode=True, delay_seconds=0.04):
        super().__init__()
        self._token = token
        self._campaign = campaign
        self._test = test_mode
        self._delay = delay_seconds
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
        all_leads = leads_data.get("leads", [])
        slice_leads = all_leads[start - 1:end]

        ok, body = api_client.get_email_body(self._token)
        if not ok:
            self.finished.emit({"error": body.get("message", "Could not load email body.")})
            return

        subject_t = body.get("subject", "")
        body_t = body.get("body", "")
        include_unsub = bool(body.get("include_unsubscribe", True))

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

            # Personalize (used for real even in test mode, so the preview is honest).
            personalize(subject_t, lead)
            message = personalize(body_t, lead)
            if include_unsub:
                message = message + "\n\n" + UNSUBSCRIBE_TEXT

            if self._test:
                sent += 1
                self.progress.emit(index, email, "would send ✓")
            else:
                # Live SMTP sending is intentionally not enabled yet.
                failed += 1
                self.progress.emit(index, email, "live sending not enabled")

            time.sleep(self._delay)

        # Record the outcome on the server (best effort).
        api_client.complete_campaign(self._token, number, sent, failed, self._test)

        self.finished.emit(
            {"sent": sent, "skipped": skipped, "failed": failed, "test": self._test}
        )
