# Security policy

## Reporting a vulnerability

Please **don't open a public issue** for a security problem.

Report it privately through GitHub: open the **Security** tab of this repository and choose **Report a vulnerability**. Include the steps to reproduce it, what an attacker could do with it, and the commit or page where you found it.

You will get an answer within a week. Once a fix is merged, you'll be credited in the release notes unless you'd rather not be.

## Supported versions

halqe is in active development and has no stable release yet. Only the latest commit on `main` receives fixes.

## How halqe protects people

| Area | Control |
|---|---|
| Passwords | Argon2id; minimum 10 characters; common-password and similarity checks |
| Login | Lockout after repeated failures (django-axes); session rotated at login; logout is POST only |
| Abuse | Per-IP rate limits on sign-up and password reset; honeypot on sign-up |
| Password reset | One-hour, single-use tokens; the same answer whether or not the account exists |
| Access control | Objects come from the logged-in user, never from an id in the request; blocked people get a 404 |
| Requests | CSRF on every form; state changes are POST only; every redirect is checked against the host |
| Uploads | Content verified, re-encoded to WebP, metadata and GPS removed, size and pixel limits, no SVG |
| Transport | HTTPS redirect, HSTS, Secure and HttpOnly cookies, `X-Frame-Options: DENY`, `nosniff`, strict referrer policy |
| Data | Logs hold ids only; secrets live in `.env`, which is never committed |

Hardening still in progress is tracked as milestone **S1** in [docs/ROADMAP.md](docs/ROADMAP.md).
