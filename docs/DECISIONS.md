# TECMS — Locked Decisions & Build Order

## Locked decisions (confirmed by owner)

| Decision | Choice | Notes |
|---|---|---|
| Default send mode | **Personalized** | One email per person, merge fields like `{full_name}`. BCC and personalization conflict — pick ONE mode per campaign, never mix silently. |
| Team devices | **Personal** | Team members use their own computers. |
| Device fingerprinting | **Dropped** (2026-06-06) | Not needed. The admin kill switch (instant disable from the server) already covers the main security need, and skipping it avoids privacy concerns on personal computers. |

## The most important design rule

**BCC vs. Personalization conflict.** BCC sends one identical email to up to 100
hidden people (cannot say each person's name). Personalization sends one separate
email per person (names/addresses merged in). The user picks ONE mode per
campaign via a clear toggle. Never silently mix them.

## Build order (never skip ahead — each phase depends on the one before)

- **Phase 0** — Foundations: tools installed, project folder, Git, decisions. ← we are here
- **Phase 1** — Server brain: Laravel + MySQL + login + access codes + API.
- **Phase 2** — Admin web panel.
- **Phase 3** — Desktop app shell (login + layout). *(Device fingerprinting dropped — see decisions above.)*
- **Phase 4** — Upload & compose features (SMTP, list, email body).
- **Phase 5** — Sending engine (rotation, limits, duplicate protection, scheduling).
- **Phase 6** — Monitoring, notifications, reports.
- **Phase 7** — Hardening & launch (security, backups, auto-update, pilot).

## Key behaviors that make TECMS special

- **Access codes:** login = email + password + a one-time code issued daily/weekly by an admin/manager.
- **Daily reset:** when the access code expires, that day's uploaded SMTP accounts and email lists are deleted automatically.
- **SMTP upload:** up to 10 sender accounts as CSV/TXT (format: `email;password`).
- **Email list:** CSV with required fields Full Name, Email, Address, Gender; optional Phone.
- **Campaigns 1–10:** each campaign takes 100 leads + 1 sender account + the email body.
- **Sending engine:** sender rotation, delay between sends, daily limits, duplicate protection, automatic retry.
- **Unsubscribe link:** required in V1 (not optional, not "later").
- **Instant disable:** admin can disable any user from the server and their app stops working.

## Things to always protect

- Never store passwords as plain readable text (use bcrypt).
- Encrypt SMTP credentials.
- Use HTTPS for all app-to-server traffic.
- Daily backups AND a tested restore before launch.
- Respect email provider sending limits; add delays; warm up new senders slowly.
