<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/banner-dark.png">
  <img alt="halqe: a ring; the circle of people you keep close" src="docs/images/banner-light.png" width="100%">
</picture>

<br>

**A private-first social network and messenger, built with Django.**<br>
Profiles, follows, private accounts and blocking today. Encrypted messaging next.

<br>

![Python](https://img.shields.io/badge/Python-3.12-22161c?style=flat-square&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.2_LTS-22161c?style=flat-square&logo=django&logoColor=white)
![Database](https://img.shields.io/badge/DB-SQLite_→_PostgreSQL-22161c?style=flat-square&logo=postgresql&logoColor=white)
![Passwords](https://img.shields.io/badge/Passwords-Argon2id-b01e46?style=flat-square)
![Lint](https://img.shields.io/badge/lint-ruff-22161c?style=flat-square&logo=ruff&logoColor=white)
![Status](https://img.shields.io/badge/status-phase_1_·_M4-d6961a?style=flat-square)

[Features](#features) ·
[Screenshots](#screenshots) ·
[Architecture](#architecture) ·
[Security](#security) ·
[Getting started](#getting-started) ·
[Roadmap](#roadmap)

</div>

---

## Why halqe

*Halqe* (حلقه) is Persian for **ring**: the small circle of people you actually keep close.
Most social apps are built to grow your audience. halqe is built the other way round:

- **Small by default.** Private accounts, follow requests you approve, and blocking that makes you disappear.
- **Messaging at the core.** Direct and group chat are the reason to come back every day; posts are how people find each other.
- **Privacy as a design rule, not a setting.** Messages are planned to be end-to-end encrypted, so the server never needs to read them.

This is also a learning project done the slow way: every feature is built to production standards, reviewed, and tested before it is merged.

## Features

| Area | What works today |
|---|---|
| **Accounts** | Sign up, log in, log out, password reset that never reveals whether an account exists |
| **Profiles** | Bio, avatar (re-encoded to WebP, EXIF and GPS stripped), public `/@username/` pages |
| **Privacy** | Private accounts, follow requests, going public approves every pending request |
| **Relationships** | Follow, unfollow, cancel request, approve, decline, block, unblock |
| **Lists** | Followers and following (newest or oldest first, paginated), follow requests, blocked accounts |
| **Blocking** | A blocked person sees a 404 on your profile, as if you don't exist; follows in both directions are removed |
| **Account deletion** | 30-day grace period; logging in again cancels it; a command purges expired accounts and keeps counters correct |
| **Design** | Light and dark themes, self-hosted fonts, installable as an app (web manifest), works without JavaScript |
| **Admin** | Django admin themed with Unfold; relationship data is read-only there and changes only through services |

Coming next: direct and group messaging, then encryption, then text posts. See the [roadmap](#roadmap).

## Screenshots

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/phones-dark.png">
  <img alt="Profile, follow menu, follow requests and followers on a phone" src="docs/images/phones-light.png" width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/landing-dark.png">
  <img alt="halqe landing page on desktop" src="docs/images/landing-light.png" width="100%">
</picture>

<sub>Screenshots follow your GitHub theme: switch between light and dark to see both.</sub>

## Architecture

Every feature follows the same four layers. Writes and reads are kept apart, so business rules live in one place and views stay thin.

```mermaid
flowchart LR
    T["Template<br/><sub>HTML, no logic</sub>"] --> V
    V["View<br/><sub>HTTP: auth, forms, redirects</sub>"] -->|write| S["Service<br/><sub>business rules, transactions</sub>"]
    V -->|read| Q["Selector<br/><sub>querysets, permissions</sub>"]
    S --> M[("Model<br/><sub>constraints in the DB</sub>")]
    Q --> M
```

| Layer | Rule |
|---|---|
| **Model** | Data rules are database constraints, not only Python checks |
| **Service** | Every change goes through a service; it returns what actually happened (`True`/`False` or a state), so the view can show an honest message |
| **Selector** | Every read goes through a selector; inactive and deleting accounts are filtered out there, once |
| **View** | Acting user is always `request.user`; state-changing views are POST-only and end in a redirect |

### Apps

```text
apps/
├── core/            base models, rate limiter, safe redirects, home
├── accounts/        custom user, profile, auth, settings, deletion
├── relationships/   follow, follow requests, block, lists
├── posts/           (planned) text posts and feed
├── moderation/      (planned) reports and review
└── matching/        (parked)
config/
└── settings/        base.py · dev.py · prod.py
templates/           one folder per app, plus shared partials
static/              css · js · fonts · img
```

### Relationship model

```mermaid
erDiagram
    USER ||--|| PROFILE : has
    USER ||--o{ FOLLOW : "follows (follower)"
    USER ||--o{ FOLLOW : "is followed (following)"
    USER ||--o{ FOLLOW_REQUEST : "asks (requester)"
    USER ||--o{ FOLLOW_REQUEST : "receives (target)"
    USER ||--o{ BLOCK : "blocks (blocker)"
    USER ||--o{ BLOCK : "is blocked (blocked)"
    PROFILE {
        bool is_private
        int followers_count
        int following_count
    }
```

Follow requests live in their own table rather than a `status` field on `Follow`, and counters are updated with `F()` expressions inside the same transaction as the row they count.

### What a viewer can see

`relationship_state(viewer, target)` answers one question with one of eight states, and every page decides from that answer:

| State | Profile | Posts and lists |
|---|---|---|
| `anonymous` | visible | public accounts only |
| `self` | visible | visible |
| `following` | visible | visible |
| `requested` · `followed_by` · `follow` | visible | public accounts only |
| `blocked` | visible, with Unblock | hidden |
| `blocked_by` | **404** | **404** |

## Security

Security is reviewed continuously, not bolted on at the end. In place today:

- **Passwords:** Argon2id, minimum 10 characters, common-password and similarity checks
- **Brute force:** login lockout with django-axes, plus per-IP rate limits on sign-up and password reset, and a sign-up honeypot
- **Requests:** CSRF on every form, POST-only state changes, every redirect checked with `url_has_allowed_host_and_scheme`
- **Access control:** objects always come from `request.user`, never from an ID in the request; user input never reaches `order_by` or `filter` without a whitelist
- **Uploads:** content is verified, re-encoded to WebP, pixel count capped, metadata stripped; SVG is never accepted
- **Production settings:** HTTPS redirect, HSTS, secure and HttpOnly cookies, `X-Frame-Options: DENY`, `nosniff`, strict referrer policy; `prod.py` refuses to start without its secrets
- **Privacy in logs:** services log ids only, never e-mails or passwords; secrets stay in `.env`, which is never committed

A full audit was run on milestone 3, and its fixes are scheduled as the **S1** milestone, before messaging ships. To report a problem, see [SECURITY.md](SECURITY.md).

## Tech stack

| | |
|---|---|
| **Backend** | Python 3.12 · Django 5.2 LTS |
| **Database** | SQLite in phase 1 · PostgreSQL in production |
| **Auth and security** | argon2-cffi · django-axes |
| **Images** | Pillow |
| **Config** | python-decouple (`.env`) |
| **Admin** | django-unfold |
| **Frontend** | Server-rendered templates · hand-written CSS · progressive-enhancement JavaScript |
| **Tooling** | ruff (lint and format) · django-debug-toolbar · gunicorn |

## Getting started

**Requirements:** Python 3.12 and Git.

```bash
git clone https://github.com/sepehrkhasto/socialnet.git
cd socialnet

python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate

pip install -r requirements/dev.txt
cp .env.example .env            # Windows: copy .env.example .env
```

Generate a secret key and put it in `.env` as `DJANGO_SECRET_KEY`:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Then create the database and run the server:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open <http://127.0.0.1:8000>. The admin lives at the path set in `DJANGO_ADMIN_URL`.

### Everyday commands

```bash
ruff check . --fix        # lint and fix the safe problems
ruff format .             # format
python manage.py check    # Django system checks
python manage.py makemigrations   # only when a model changed
python manage.py migrate
```

### Management commands

| Command | What it does |
|---|---|
| `delete_expired_accounts` | Permanently deletes accounts whose 30-day grace period has ended, keeping follower counts correct |
| `recount_follows` | Recomputes every follower and following counter from the real rows (repair tool) |

### Configuration

All settings come from environment variables (see [`.env.example`](.env.example)):

| Variable | Purpose |
|---|---|
| `DJANGO_SECRET_KEY` | Required. Never commit it |
| `DJANGO_DEBUG` | `True` only in development |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated host names |
| `DJANGO_ADMIN_URL` | Admin path; use a hard-to-guess one in production |
| `DB_ENGINE` | `sqlite` or `postgres`, plus the `DB_*` connection values |

## Roadmap

```text
Phase 1   ███████░░░░░░░░░░░░░  ~35%
M4 relationships   ███████████████████░  final checks and merge
```

| Milestone | Scope | Status |
|---|---|---|
| M0 to M3 | Project setup, custom user, accounts, profiles, settings, security basics | ✅ Done |
| **M4** | Follow, requests, private accounts, block, lists, profile actions | 🟡 Final checks |
| M5 | Direct messages: models, services, REST API with DRF, polling client | ⏳ Next |
| M6 | Group chat: roles, reply, forward, attachments infrastructure (off) | ⏳ |
| S1 · T1 | Security hardening from the audit · automated test suite | ⏳ |
| E2E v1 | End-to-end encrypted messages in the browser (libsodium / WebCrypto) | ⏳ |
| D1 | Deploy, CI with GitHub Actions, scripted CD | ⏳ |
| M7 to M10 | Text posts, search, moderation, verified badge | ⏳ |
| Phase 2 | PostgreSQL, Redis, Celery, WebSockets with Django Channels | 🔭 |
| Phase 3 | Signal protocol for direct messages, MLS for groups | 🔭 |

Every task, with its acceptance criteria, is in **[docs/ROADMAP.md](docs/ROADMAP.md)**.

## Design

The interface is called **Yalda**, after the longest night of the Persian year, when families sit together in one circle.

| Token | Light | Dark | Used for |
|---|---|---|---|
| `--ground` | `#f2eff0` | `#120c10` | page background |
| `--ink` | `#22161c` | `#f4ecef` | text, primary buttons |
| `--pom` (pomegranate) | `#b01e46` | `#f0517a` | brand, focus ring, links |
| `--saffron` | `#d6961a` | `#f0b445` | highlights |
| `--pistachio` | `#46753a` | `#8ec46c` | success |

Type: **Bricolage Grotesque** for display, **Hanken Grotesk** for text, both self-hosted under the SIL Open Font License. Every text colour pair is checked at a contrast of 4.5 or more.

## Conventions

- One change, one service function; one question, one selector
- `get_or_create` instead of `exists()` then `create()`, so races can't create duplicates
- A loop over a foreign key gets `select_related`, so lists never run one query per row
- `try` wraps only the line that can fail
- Before finishing a piece, ask what the next layer will need from it

## License

All rights reserved. The fonts in `static/fonts/` are under the SIL Open Font License (see `static/fonts/OFL.txt`).

<div align="center">
<br>
<sub>Built in Tehran by <a href="https://github.com/sepehrkhasto">Sepehr</a>, one careful step at a time.</sub>
</div>
