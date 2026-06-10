# SendBlaster — Full Requirements (User Desktop App)

Confirmed by owner 2026-06-08. The reference design is `sendblaster-user-app.jsx`
(visual reference only). Build screen-by-screen, light theme, confirm each.

## Email SMTP
- Email + password listed (accounts used to send).
- Upload system: CSV or TXT, format `email;password`.
- Daily reset: previous day's SMTP removed automatically when the access code expires.
- Up to **10** email IDs.

## Email List
- CSV upload.
- Fields: Full name (req), Email (req), Address (req), Gender (req), Phone (optional).
- The list is shown.
- Daily reset: previous day's list removed automatically at code expiry.

## Email Body
- Template name.
- Subject writing option.
- Personalize: same message, merged per recipient (name, address, gender …) from the list.
- Full Gmail-like body editor.
- HTML and TEXT formats.
- Template upload (HTML, TXT).
- PDF upload.
- Unsubscribe link button — adds "You may unsubscribe to stop receiving our emails." to the body.

## Email Template (NEW)
- Upload HTML or plain-text template.
- Template list shown.
- Edit button → opens the Email Body page to edit that template.

## Subjects (NEW)
- New subject: subject name + subject line + Add button.
- Subject list shown, each with a generated code number (e.g. SUB-001).

## Email Campaign (EXPANDED)
- New campaign setup:
  - Sending limit: **1–350** emails.
  - List select: choose a range from the list (1–20000), **auto-suggested** so each
    campaign continues where the last ended (e.g. C1 = 1–200, C2 = 201–400…), max 350 each.
  - Choose template(s): single or multiple.
  - Select account: only **1** SMTP account; an account already used by a set-up or
    completed campaign **cannot** be reused.
  - Select subject from the subject list.
  - Schedule sending OR instant send.
- Campaign list with summary details.
- Campaign edit option.
- Multi-select + "run selected" option.

## History (NEW)
- Total email sent.
- Completed campaign details (permanent record).

## Profile (NEW)
- Profile name.
- Email address.
- Password change option.
