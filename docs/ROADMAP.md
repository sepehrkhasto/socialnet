# halqe roadmap

The single source of truth for what is done, what is next and why.
Updated **29 November 2026 (8 Azar 1405)**.

**Legend:** `[x]` done · `[ ]` to do · 🟡 in progress · ⏳ planned · 🔭 later phase
**Owner tags:** **(S)** Sepehr writes it · **(C)** Claude writes it, Sepehr reviews it

---

## Contents

1. [Where we are](#where-we-are)
2. [Timeline](#timeline)
3. [Phase 1: the first usable halqe](#phase-1-the-first-usable-halqe)
4. [Phase 2: real-time and scale](#phase-2-real-time-and-scale)
5. [Phase 3 and beyond](#phase-3-and-beyond)
6. [Decisions](#decisions)
7. [Engineering rules](#engineering-rules)
8. [Definition of done](#definition-of-done)

---

## Where we are

```text
Phase 1   ███████░░░░░░░░░░░░░  ~35%
M4        ███████████████████░  code complete, final checks
```

**Path:** M4 → DRF study → M5 direct messages → M6 groups → S1 security → T1 tests → E2E v1 → D1 deploy → M7 posts → …

halqe is built alongside a study plan (LPIC-1, Network+, Docker), so project time is fixed per day and the learning plan wins when they collide.

---

## Timeline

| Window | Project work | Study track |
|---|---|---|
| **Azar 1405**<br><sub>29 Nov – 21 Dec 2026</sub> | Finish M4 (9–12 Azar) · read the DRF notes (14–28 Azar) | LPIC-1, Network+ |
| **Dey 1405**<br><sub>22 Dec 2026 – 20 Jan 2027</sub> | M5 direct messages with DRF (to 19 Dey) · M6 groups (to 29 Dey) | Docker |
| **Bahman 1405**<br><sub>21 Jan – 19 Feb 2027</sub> | University exams first · then S1 security and T1 tests | CI/CD, Nginx and a VPS |
| **Esfand 1405**<br><sub>20 Feb – 20 Mar 2027</sub> | E2E v1 for DMs, then groups · deploy with CI/CD · **halqe online** | Redis, Celery, applied security |
| **Farvardin 1406 →** | Phase 2 on a new server | Branch chosen at the 29 Esfand gate |

---

## Phase 1: the first usable halqe

Runs on PythonAnywhere with SQLite. Goal: friends can sign up, follow each other and chat.

### ✅ M0 – M2 · Foundation

- [x] Project layout, `config/settings/{base,dev,prod}.py`, `.env` with python-decouple
- [x] Custom `User` (`AbstractBaseUser` + `PermissionsMixin`) and manager
- [x] `TimeStampedModel` and soft-delete base models in `core`
- [x] ruff configuration, `.gitignore`, `.env.example`

### ✅ M3 · Accounts

- [x] Sign up (honeypot, per-IP rate limit), log in, log out (POST only)
- [x] Password reset that never reveals whether the account exists
- [x] Profile page at `/@username/`, bio, avatar (WebP re-encode, EXIF and GPS removed, pixel cap)
- [x] Settings: privacy, change password, delete account with 30-day grace period
- [x] Argon2id hashing, django-axes lockout, username rules and reserved names
- [x] `delete_expired_accounts` command
- [x] Landing page, light and dark theme, self-hosted fonts, app icons, web manifest
- [x] Admin themed with Unfold
- [x] Full security audit (report kept private; fixes scheduled as S1)

### 🟡 M4 · Relationships

**Models**
- [x] `Follow`, `FollowRequest`, `Block` with database constraints and migrations **(S)**
- [x] Read-only admin: changes only through services **(C)**

**Services** (every one returns whether something actually changed)
- [x] `follow_user` → `"following"` or `"requested"` **(S)**
- [x] `unfollow_user`, `cancel_follow_request`, `approve_follow_request`, `decline_follow_request` **(S)**
- [x] `block_user` (removes follows and requests both ways), `unblock_user` **(S)**
- [x] `approve_all_follow_requests` when an account goes public **(S)**
- [x] `recount_follows` repair command **(S)**
- [x] `purge_account`: row lock, re-check inside the transaction, counters decremented through `unfollow_user` **(C)**

**Selectors**
- [x] `relationship_state` (8 states) and `has_incoming_request` **(S)**
- [x] `can_view_posts(*, state, target)`: takes the state the view already computed, so it runs no extra queries **(C)**
- [x] `followers_of`, `following_of`, `pending_requests_for`, `blocked_users_of`: hide inactive and deleting accounts, `select_related` the profile **(S)**

**Views and URLs**
- [x] `safe_next_url` against open redirects **(S)**
- [x] `RelationshipActionView` base class: POST only, target lookup, safe redirect back **(C)**
- [x] Seven action views with user-facing messages **(S + C)**
- [x] `ReturnToFollowRequestsMixin` so approve and decline return to the requests page **(C)**
- [x] `ProfileFollowListView` base: 404 when blocked, privacy gate, whitelisted `?sort=` **(S + C)**
- [x] Followers, following, follow requests, blocked accounts (own lists take no username: no IDOR) **(S)**
- [x] `ProfileView` passes relationship state, incoming request and privacy gate to the template **(C)**

**Templates (C)**
- [x] Follow button for every state, with `<details>` menus that work without JavaScript
- [x] "X wants to follow you" banner with Confirm and Delete
- [x] Clickable follower and following counts; tabs, sorting, pagination, empty and locked states
- [x] Follow requests and blocked accounts pages, linked from Settings
- [x] Yalda redesign across every page

**Finish**
- [ ] Manual check of every state: anonymous, self, public and private, requested, following, blocked, blocked-by, deleting account **(S)**
- [ ] Commit, push, merge `feat/relationships` into `main` **(S)**
- [ ] *Optional:* pending-requests badge in the tab bar (context processor) **(C)**

> **Done when** every state above is checked by hand and `main` contains M4.

### ⏳ DRF study (14–28 Azar)

- [ ] Serializers and ModelSerializer
- [ ] APIView, generic views, ViewSets and routers
- [ ] Authentication (Session, Token, JWT) and permissions
- [ ] Filtering, pagination, N+1 in APIs, API tests
- [ ] Every exercise in the notes, run locally

> Messaging is built API-first with DRF. Services and selectors stay exactly as they are; only the view layer becomes an API.

### ⏳ M5 · Direct messages (API-first)

**Design rule:** *storing* a message is separate from *delivering* it. Phase 2 swaps polling for WebSockets by replacing `publish()` and the JavaScript transport only.

**Models**
- [ ] `Conversation` with `kind` = `direct` or `group` (one model for both)
- [ ] `ConversationMember` with `role` and `last_read_message`
- [ ] `Message` with `client_id` (UUID), unique on `(sender, client_id)` so a retried send never duplicates
- [ ] Index on `(conversation, id)` for fast polling

**Services**
- [ ] `start_direct` (or return the existing conversation), `send_message`, `mark_read`, delete-for-me
- [ ] `publish(event)` called with `transaction.on_commit`; does nothing in phase 1
- [ ] Rules: blocked means no messages; non-followers land in "message requests"

**Selectors**
- [ ] Inbox: last message and unread count per conversation, one query
- [ ] `messages_after(id)`: cursor by `id`, never by time
- [ ] `can_message(sender, target)`

**API (DRF)**
- [ ] `SessionAuthentication` + CSRF for the browser (JWT is kept for a future mobile app: a token in browser storage can be stolen by XSS)
- [ ] Default permission `IsAuthenticated`; object permission `IsConversationMember` (no IDOR)
- [ ] Serializers with explicit fields only
- [ ] Endpoints under `/api/v1/`: conversations, messages (cursor pagination), send, mark read, poll
- [ ] One event shape for every update: `{"type": "message.created", ...}`
- [ ] Throttling on send

**Client (C)**
- [ ] Inbox and conversation screens, unread badges
- [ ] `PollingTransport`: about 3 s while a chat is open, about 30 s in the background, nothing when the tab is closed
- [ ] Optimistic send with `client_id`

**Ready for encryption later**
- [ ] No server logic reads message text (no server-side search inside messages)
- [ ] Message text passes only through the service

> **Done when** two accounts can chat, a retried send never duplicates, a non-member gets 403/404 on every endpoint, and tests cover the services and permissions.

### ⏳ M6 · Group chat

- [ ] Same `Conversation` with `kind = group`; name and photo
- [ ] Create a group, add and remove members, leave
- [ ] Roles: owner and admin; transfer ownership; owner can't leave without handing over
- [ ] Reply (`reply_to`) and forward
- [ ] Attachments infrastructure behind `ATTACHMENTS_ENABLED = False`
- [ ] Rules: only people you may add; blocks respected inside groups
- [ ] API endpoints and permissions per role; UI wiring **(C)**

> **Done when** a group of three can chat, roles are enforced by the API, and tests cover every role rule.

### ⏳ S1 · Security hardening (before messaging goes live)

- [ ] Read the real client IP behind the host's proxy (trusted header only in production); django-axes uses the same function
- [ ] Shared rate-limit cache (`DatabaseCache`); check the IP limit before creating any other key
- [ ] Failed-login counters per account and per IP, on top of axes
- [ ] Password re-checks in Settings go through `authenticate()`
- [ ] Log out every session of an account pending deletion
- [ ] Reject requests larger than 3 MB early (413)
- [ ] Content-Security-Policy, Permissions-Policy, `Cache-Control: private, no-store` for logged-in pages
- [ ] Production refuses the default admin path
- [ ] API-specific: throttling, CSRF on session-authenticated writes, explicit serializer fields

### ⏳ T1 · Automated tests

- [ ] Turn the audit's 75 checks into the project's regression suite **(C)**
- [ ] Service tests for M2 – M4 (15 are drafted) **(S)**
- [ ] View and API tests for M4 – M6, including every relationship state
- [ ] Query-count tests for lists (no N+1)

### ⏳ E2E v1 · Encrypted messages

- [ ] Keys are created and kept in the browser; the server stores public keys only
- [ ] Vetted cryptography only (libsodium or WebCrypto); nothing hand-rolled
- [ ] Direct messages first, then groups
- [ ] Password-protected key backup, so a cleared browser doesn't lose history
- [ ] Honest limits, written in the app: one device per account, no forward secrecy, the server still sees who talks to whom and when

### ⏳ D1 · Deploy

- [ ] Staging settings (SQLite), `.env` on the server, read-only deploy key for `git pull`
- [ ] `ALLOWED_HOSTS`, private admin path, `collectstatic`, media mapping
- [ ] Invite-only sign-up for the beta
- [ ] Real e-mail (SMTP) with SPF, DKIM and DMARC
- [ ] Error monitoring (Sentry with `send_default_pii=False`)
- [ ] Daily jobs: `delete_expired_accounts`, `axes_reset_logs --age 30`
- [ ] Database and media backups
- [ ] **CI:** GitHub Actions runs `ruff check`, `ruff format --check`, the test suite and `pip-audit` on every push; merging needs a green run
- [ ] **CD:** `deploy.sh` (pull, install, migrate, collectstatic, reload), triggered after a merge to `main`
- [ ] Lock dependencies with hashes (`pip-compile --generate-hashes`)
- [ ] Check first that the host is reachable from Iran without a VPN

> Polling on a small host suits tens of people, not hundreds at once. That limit is the main reason for phase 2.

### ⏳ M7 · Posts

- [ ] Text posts, feed, saved posts
- [ ] Every post read goes through `can_view_posts`
- [ ] Likes and comments (to decide)
- [ ] Image posts written but off (`POST_IMAGES_ENABLED = False`)
- [ ] One shared image service for avatars and posts: no 500 on truncated files, cheaper JPEG decoding, upload limit per user, row lock when replacing a file

### ⏳ M8 · Search

- [ ] Search people by username; hide deleting accounts and people who blocked you

### ⏳ M9 · Moderation

- [ ] Report a post, message or person; review in the admin
- [ ] A limited admin for moderators, without `change_user`
- [ ] Admin uploads go through the image service

### ⏳ M10 · Verified badge

- [ ] `is_verified` on the profile, set only from the admin
- [ ] Badge next to the name in profiles, lists, search and messages
- [ ] Log of who verified whom
- [ ] Reject look-alike usernames (`halqe.official`, `support.halqe`)

### ⏳ Before going public

- [ ] E-mail verification at sign-up (also stops sign-up revealing registered e-mails)
- [ ] CAPTCHA on sign-up, reset and repeated failed logins
- [ ] Two-factor authentication for staff
- [ ] Notification e-mail when a password changes
- [ ] One-year HSTS
- [ ] Terms, privacy policy, minimum age
- [ ] Every claim on the landing page is true

---

## Phase 2: real-time and scale

🔭 From Farvardin 1406, on a new server that doubles as a networking lab.

- [ ] PostgreSQL, Redis, Celery and a message broker
- [ ] WebSockets with Django Channels: `publish()` and `WebSocketTransport`; models, services, API and event shapes stay unchanged
- [ ] Image posts switched on
- [ ] Logic still in views (rate limits, honeypot, cancel-deletion-on-login) moved into services
- [ ] Notifications, stories, channels
- [ ] Server built by hand: Nginx, TLS, firewall, VPN, monitoring, separated service networks
- [ ] Security review of the API

## Phase 3 and beyond

- 🔭 Signal protocol for direct messages, MLS for groups (forward secrecy, multiple devices)
- 🔭 Zero-knowledge features
- 🔭 Matching (parked)

---

## Decisions

| Decision | Why |
|---|---|
| halqe is a messenger with profiles and posts | Messages bring people back daily; posts help them find each other |
| Follow requests are their own table | A pending request and a follow have different rules and lifetimes |
| A blocked person sees a 404 | Blocking should feel like you don't exist to them |
| Unblocking does not restore old follows | Restoring them silently would surprise both people |
| Going public approves every pending request | A public account has nothing left to approve |
| Relationship admin is read-only | Every change must pass through the services and keep counters right |
| Direct and group chat share one `Conversation` model | One set of services, selectors and endpoints for both |
| Messaging is API-first with DRF | The same API serves polling now, WebSockets and a mobile app later |
| Polling in phase 1, written for WebSockets | The host can't hold sockets; the switch must touch only delivery |
| Session auth for the browser, JWT only for mobile | Tokens in browser storage can be stolen by XSS |
| Encryption uses vetted libraries only | Hand-written cryptography is the classic way to get it wrong |
| CSP before encryption | An XSS could otherwise steal the keys |
| Text posts first, image infrastructure built but off | Storage limits on the phase 1 host |
| Verified badge only from the admin, owner first | Trust must not be self-service |
| django-unfold pinned to 0.110.x | Matches the Python version on the development machine |

## Engineering rules

**Database**
- Data rules are constraints in the database, not only checks in Python
- Counters change with `F()` and `update()`, never read-add-write
- `get_or_create` instead of `exists()` then `create()`
- Count what `delete()` removed, then adjust counters by that
- A loop over a foreign key gets `select_related`
- Return querysets lazily; don't wrap them in `list()`

**Services and selectors**
- Already done → return quietly; not allowed → raise
- Say what happened (`True`/`False` or a state) so the view can show an honest message
- Log only what really happened, and only with ids
- Two independent facts → two functions
- Write each rule once

**Views and security**
- User input never goes straight into `order_by` or `filter`: whitelist it
- The acting user is always `request.user`
- State-changing views are POST only and end in a redirect
- Never redirect to `next` without `safe_next_url`
- `try` wraps only the line that can fail
- Repeated view logic becomes a base class

**Process**
- Before finishing a piece, ask what the next layer needs from it
- Check every user state: anonymous, self, public and private, blocked and blocked-by, deleting

## Definition of done

A task is done when:

1. `ruff check .` and `ruff format --check .` are clean
2. `python manage.py check` passes, and migrations exist for every model change
3. Every user state was checked, by hand or by a test
4. User-facing text is written, and error messages say what to do next
5. No secret, e-mail or password reaches a log, a template or a commit
6. It is committed with a clear message and pushed; milestones are merged into `main`
