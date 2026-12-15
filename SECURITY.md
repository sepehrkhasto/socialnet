# Security policy

## Reporting a vulnerability

This is a personal learning project, not a production service. If you find a security problem, please do not open a public issue. Use the **Security** tab of this repository and choose **Report a vulnerability**, and include the steps to reproduce it. I will respond when I can; there is no guaranteed response time.

## Supported versions

There is no stable release. Only the latest commit on `main` is maintained.

## Implemented controls

| Area | Control |
|---|---|
| Passwords | Argon2id; minimum 10 characters; similarity, common-password and numeric-only checks |
| Login | Lockout after 5 failed attempts (django-axes); logout is POST only |
| Abuse limits | Per-IP rate limit and a honeypot field on sign-up; per-IP and per-email limits on password reset |
| Password reset | Tokens expire after one hour; the response is the same whether or not the account exists |
| Access control | Blocked users get a 404 on the blocker's profile; relationship actions are POST only |
| Redirects | The `next` parameter is accepted only for the current host |
| Uploads | Avatar format is checked from file content (JPEG, PNG or WebP), with limits on file size and pixel count; the image is re-encoded to WebP, which drops EXIF and GPS data |
| Transport (production settings) | HTTPS redirect, HSTS, Secure and HttpOnly cookies, `X-Frame-Options: DENY`, `nosniff`, `same-origin` referrer policy |
| Configuration | Secrets are read from `.env`, which is git-ignored |

## Known gaps

These are not fixed yet. See "Known limitations" in the [README](README.md) and milestone S1 in [docs/ROADMAP.md](docs/ROADMAP.md).

- Rate-limit counters are kept in local memory and are not shared between processes.
- The client IP is read from `REMOTE_ADDR`, which is wrong behind a reverse proxy.
- No Content-Security-Policy header is set.
- There are no automated tests for any of the controls above.
