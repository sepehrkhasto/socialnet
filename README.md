# halqe

A private-first social network built with Django 5.2 LTS. The repository is named `socialnet`.

This is a personal learning project. It is not deployed, and it has no automated tests yet.

## Status

Done: accounts, profiles, private accounts with follow requests, blocking, and account deletion with a grace period.

Not started: direct messages, groups, posts. The `matching`, `moderation` and `posts` apps are empty scaffolds. The plan is in [docs/ROADMAP.md](docs/ROADMAP.md).

## Features

- Sign up, log in, log out, password reset
- Profile pages at `/@username/` with a bio and an avatar
- Private accounts: follow requests that the owner approves or declines
- Follow, unfollow, block, unblock; paginated followers, following, requests and blocked lists
- Account deletion with a 30-day grace period
- Light and dark themes with self-hosted fonts
- Django admin themed with django-unfold

## Engineering notes

**Services and selectors.** Writes go through service functions and reads through selector functions (`apps/relationships/services.py`, `selectors.py`). Views call them and contain no query logic.

**Constraints in the database.** `Follow`, `FollowRequest` and `Block` each have a unique-pair constraint and a check constraint that rejects self-references, so the rules hold even when code bypasses the services.

**Blocking.** A blocked user gets a 404 on the blocker's profile instead of a "you are blocked" page. Blocking also removes follows and pending follow requests in both directions.

**Passwords and login.** Passwords use Argon2id. django-axes locks a username and IP pair for 15 minutes after 5 failed logins.

**Abuse limits.** Sign-up is limited to 5 per hour per IP and has a honeypot field. Password reset is limited to 5 per hour per IP and 3 per hour per email address, and responds the same way whether or not the account exists.

**Avatars.** Uploads are re-encoded. EXIF orientation is applied to the pixels first, then all metadata, including GPS, is dropped.

**Account deletion.** Requesting deletion sets a timestamp. Logging in again cancels it. The management command `delete_expired_accounts` removes accounts after 30 days.

**Redirects.** The `next` parameter goes through `safe_next_url`, which only accepts URLs for the current host.

**Settings.** Settings are split into `base`, `dev` and `prod`. Development runs on SQLite. The production settings refuse to start unless the database is PostgreSQL, and they enable secure cookies, HTTPS redirect and HSTS.

## Known limitations

- There are no automated tests. Nothing in the project, including the services, the constraints and the permission checks, is covered by tests yet.
- Rate limits use Django's default cache, which is local memory. Counters are per process and reset on restart, so they would not be shared between several workers. No shared cache is configured.
- The client IP is read from `REMOTE_ADDR`. Behind a reverse proxy every request would appear to come from the proxy until a trusted forwarded header is configured.
- Known security gaps are listed in [SECURITY.md](SECURITY.md). The planned fixes (milestone S1 in the [roadmap](docs/ROADMAP.md)) come before any messaging feature.
- Not deployed, and the production settings have not been run against a real server.

## Stack

Python 3.12, Django 5.2 LTS, SQLite (development), PostgreSQL (production), argon2-cffi, django-axes, django-unfold, Pillow, python-decouple, ruff.

## Running locally

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements/dev.txt
cp .env.example .env             # set DJANGO_SECRET_KEY
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Lint and format: `ruff check .` and `ruff format .`.

## Project layout

```text
apps/
  accounts/        users, profiles, authentication, account deletion
  relationships/   follows, follow requests, blocks
  core/            shared base models, rate limiting, helpers
  matching/ moderation/ posts/   not implemented
config/settings/   base, dev, prod
templates/ static/
```

See [SECURITY.md](SECURITY.md) for the security policy.
