# SendBlaster — Team Email Campaign Management System

A company-controlled email campaign tool for the Nebs-IT Solution Ltd remote team.

**Owner:** SM Naymur Rahman Nabil · **Company:** Nebs-IT Solution Ltd

## What it is (in plain language)

Two programs that talk to each other over the internet:

- **The Server (the "brain")** — runs online 24/7. Handles login, users, access
  codes, permissions, and all records/logs. It never sends email itself.
- **The Desktop App (the "worker")** — installed on each team member's computer
  (Windows **and** Linux). Where they log in, upload sender accounts and lists,
  write the message, and send campaigns.

## Technology (do not change without the owner's approval)

| Part | Tool |
|---|---|
| Server OS | Ubuntu 24.04 (Linux) |
| Backend / API | Laravel (PHP) |
| Database | MySQL |
| Admin web panel | Laravel + web UI |
| Desktop app | Python + PySide6 (Windows + Linux) |
| App ↔ Server | REST API over HTTPS |
| Login security | JWT + bcrypt |
| Server packaging | Docker |

## Folders

- `server/` — the Laravel server brain (Phase 1)
- `desktop/` — the Python desktop app (Phase 3)
- `docs/` — notes and decisions

## Current phase

**Phase 0 — Foundations.** See `docs/DECISIONS.md` for locked decisions and the
full build order.
