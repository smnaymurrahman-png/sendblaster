# SendBlaster — Locked Decisions & Build Order

## Locked decisions (confirmed by owner)

| Decision | Choice | Notes |
|---|---|---|
| Send mode | **Personalized ONLY** (2026-06-06) | One email per person, merge fields like `{full_name}`, `{address}`, `{gender}`. Owner chose personalized-only for V1; **BCC dropped** (it cannot show each person's name, which conflicts with the core requirement). BCC may be added later as an optional toggle. |
| Team devices | **Personal** | Team members use their own computers. |
| Device fingerprinting | **Dropped** (2026-06-06) | Not needed. The admin kill switch (instant disable from the server) already covers the main security need, and skipping it avoids privacy concerns on personal computers. |

## The most important design rule

**BCC vs. Personalization conflict.** BCC sends one identical email to up to 100
hidden people (cannot say each person's name). Personalization sends one separate
email per person (names/addresses merged in). They cannot be combined in one
email. **Decision (2026-06-06): V1 is Personalized only** — every campaign sends a
separate, name-merged email per person. BCC is not built in V1.

## Build order (never skip ahead — each phase depends on the one before)

- **Phase 0** — Foundations: tools installed, project folder, Git, decisions. ← we are here
- **Phase 1** — Server brain: Laravel + MySQL + login + access codes + API.
- **Phase 2** — Admin web panel.
- **Phase 3** — Desktop app shell (login + layout). *(Device fingerprinting dropped — see decisions above.)*
- **Phase 4** — Upload & compose features (SMTP, list, email body).
- **Phase 5** — Sending engine (rotation, limits, duplicate protection, scheduling).
- **Phase 6** — Monitoring, notifications, reports.
- **Phase 7** — Hardening & launch (security, backups, auto-update, pilot).

## Key behaviors that make SendBlaster special

- **Access codes:** login = email + password + a one-time code issued daily/weekly by an admin/manager.
- **Daily reset:** when the access code expires, that day's uploaded SMTP accounts and email lists are deleted automatically.
- **SMTP upload:** up to 10 sender accounts as CSV/TXT (format: `email;password`).
- **Email list:** CSV with required fields Full Name, Email, Address, Gender; optional Phone.
- **Campaigns 1–10:** each campaign takes 100 leads + 1 sender account + the email body.
- **Sending engine:** sender rotation, delay between sends, daily limits, duplicate protection, automatic retry.
- **Unsubscribe link:** required in V1 (not optional, not "later").
- **Instant disable:** admin can disable any user from the server and their app stops working.

## Storage of uploads (decided 2026-06-06)

- Uploaded **SMTP accounts** and **email lists** are stored **on the server**
  (encrypted at rest), tied to the user and the current day — not only on the
  laptop. This keeps them company-controlled and lets them **auto-delete
  centrally** when the daily access code expires. The desktop app uploads them,
  lists them, and fetches them at send time.

## Live sending (decided 2026-06-07)

- The desktop app does the actual SMTP sending (server never sends). So at
  send time the app fetches the chosen sender's decrypted password from the
  server via an **owner-only, authenticated** endpoint. Passwords stay
  encrypted at rest and are only ever returned to the authenticated user who
  uploaded them. (Revisit if we add stricter handling later.)
- **SMTP host/port** is inferred from the sender's email domain (gmail →
  smtp.gmail.com:587, etc.; custom domains try smtp.<domain>:587). A
  per-account host field can be added later if needed.
- Gmail/most providers require an **App Password** (not the normal login
  password) for app SMTP login.
- Safety: always offer a **real test to one address** before bulk sending,
  and show a clear confirmation before any live send.

## Things to always protect

- Never store passwords as plain readable text (use bcrypt).
- Encrypt SMTP credentials.
- Use HTTPS for all app-to-server traffic.
- Daily backups AND a tested restore before launch.
- Respect email provider sending limits; add delays; warm up new senders slowly.
