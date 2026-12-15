# Roadmap

Status of planned work. Items are not scheduled; the order below is the intended order.

## Done

- **Foundation.** Project layout, split settings (`base`, `dev`, `prod`), custom `User` model, shared base models.
- **Accounts.** Sign up, log in, log out, password reset, profiles, avatars, privacy setting, password change, account deletion with a 30-day grace period, Argon2id, login lockout, rate limits.
- **Relationships.** Follow, unfollow, follow requests, approve and decline, block and unblock, followers, following, requests and blocked lists, database constraints, `recount_follows` repair command.

Open item on relationships: every relationship state (anonymous, self, public, private, requested, following, blocked, blocked-by, pending deletion) still needs a manual check.

## Planned

### Direct messages

- `Conversation`, `ConversationMember` and `Message` models. A message carries a client-generated UUID, unique per sender, so a retried send does not create a duplicate.
- Services for starting a conversation, sending, marking as read and deleting a message for one user. Blocked users cannot message each other.
- API with Django REST Framework, session authentication and CSRF, and an object permission that limits each conversation to its members.
- Polling for new messages. Storing a message is kept separate from delivering it so that polling can later be replaced.

### Group chat

- Groups on the same `Conversation` model, with owner and admin roles, adding and removing members, and leaving.

### Security hardening (S1)

- Read the real client IP behind a reverse proxy, from a trusted header only.
- Use a shared cache for rate limits instead of local memory.
- Failed-login counters per account and per IP, in addition to django-axes.
- Content-Security-Policy and Permissions-Policy headers; no-store caching for logged-in pages.
- Reject oversized requests early; end all sessions of an account pending deletion; re-check the password in settings through `authenticate()`.
- API-specific checks: throttling and explicit serializer fields.

### Automated tests (T1)

- Service tests for accounts and relationships.
- View and API tests, including every relationship state.
- Query-count tests for list views.
- Turn the findings of the security review into regression tests.

### End-to-end encrypted messages

- Keys are generated and kept in the browser; the server stores public keys only.
- A vetted library (libsodium or Web Crypto), nothing hand-written.
- Documented limits: one device per account, no forward secrecy, and the server still sees who talks to whom and when.

### Deployment

- Production settings on a real server with PostgreSQL, a private admin path and real e-mail.
- CI on every push: `ruff`, the test suite and `pip-audit`.
- Scheduled jobs for `delete_expired_accounts` and cleanup of old login-attempt records.
- Database and media backups.

### Later

- Text posts and a feed, with every read going through `can_view_posts`.
- Search by username.
- Reports and moderation.
- Before any public launch: e-mail verification, CAPTCHA, two-factor authentication for staff, a privacy policy.
- Real-time delivery with WebSockets on PostgreSQL and Redis.
