# Closira 

Engineering intern take-home for Closira, an AI-powered customer communication platform for SMBs. Both tracks (backend + frontend) submitted in a single repository per the brief.

- **`/backend`** — REST API + async worker for Closira's inbound enquiry pipeline. FastAPI, PostgreSQL 16, Celery + Redis, Docker Compose. 27 tests.
- **`/frontend`** — React Native mobile dashboard built with Expo + NativeWind. 5 screens, 15 reusable components, mock data shaped to match the backend's API contract.

**Walkthrough video:** _<link to be added>_

---

## Repository layout

```
closira-assignment/
├── backend/
│   ├── app/
│   ├── alembic/
│   ├── tests/
│   ├── docker-compose.yml
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── requests.http
│   └── postman_collection.json
├── frontend/
│   ├── App.tsx
│   ├── src/
│   │   ├── components/
│   │   ├── screens/
│   │   ├── navigation/
│   │   ├── theme/
│   │   ├── types/
│   │   └── utils/
│   ├── mock/
│   ├── tailwind.config.js
│   ├── package.json
│   └── README.md
└── README.md
```

---

## How the two halves relate

The brief explicitly says the frontend should **not** call the live backend — frontend evaluation is about UI/UX, not integration. So the two services run independently.

**However**, the frontend's `/mock` JSON files use the **exact same field names, enums, and timestamp formats as the backend's API responses**. A reviewer can open `backend/app/schemas/enquiry.py` and `frontend/mock/leads.json` side by side and see one shared data contract.

This was deliberate — it demonstrates API-readiness (which the brief explicitly looks for) without burning time on integration the brief excluded.

---

## Tech stack at a glance

| Layer | Backend | Frontend |
|---|---|---|
| Language | Python 3.11 | TypeScript |
| Framework | FastAPI 0.115 | Expo (React Native) |
| Persistence | PostgreSQL 16 + SQLAlchemy 2.0 | Mock JSON files |
| Async | Celery 5.4 + Redis 7 | — |
| Logging | structlog (JSON) | — |
| Styling | — | NativeWind (Tailwind for RN) |
| Migrations | Alembic | — |
| Tests | pytest (27 tests) | — |
| Containerization | Docker Compose | — |

---

# Backend

REST API + async worker for Closira's inbound customer enquiry pipeline. Accepts customer enquiries from WhatsApp, email, and phone calls. Runs each through a keyword-based SOP (Standard Operating Procedure) matcher in a background worker. Generates a suggested response if matched, auto-escalates if not. Also schedules follow-ups (delivered later via Celery countdown), supports manual escalation, and serves the full conversation timeline.

## Architecture

```
                          ┌────────────────────────┐
                          │   Client (Swagger UI,  │
                          │   curl, mobile app)    │
                          └──────────┬─────────────┘
                                     │ HTTP
                                     ▼
                  ┌──────────────────────────────────────┐
                  │         FastAPI  (uvicorn)           │
                  │                                      │
                  │   Routers → Services → SQLAlchemy    │
                  │                                      │
                  └──┬───────────────────┬───────────┬───┘
                     │ enqueue task      │ read/write│
                     ▼                   ▼           ▼
              ┌───────────┐        ┌──────────────────┐
              │   Redis   │        │   PostgreSQL 16  │
              │  (broker) │        └────────▲─────────┘
              └─────┬─────┘                 │
                    │ task                  │ read/write
                    ▼                       │
              ┌──────────────────────────────────────┐
              │           Celery Worker              │
              │  ┌────────────────┐ ┌──────────────┐ │
              │  │process_enquiry │ │send_followup │ │
              │  │ • match SOP    │ │ • countdown  │ │
              │  │ • auto-escalate│ │ • deliver msg│ │
              │  └────────────────┘ └──────────────┘ │
              └──────────────────────────────────────┘
                                  │
                                  └─→ Structured JSON logs (stdout)
```

### Request lifecycle — a new enquiry

1. `POST /enquiry` — API validates payload, writes Enquiry + initial ConversationMessage + `created` StatusEvent in one transaction, returns 202 with the enquiry id.
2. API enqueues `closira.process_enquiry(enquiry_id)` on the Redis broker.
3. Celery worker picks it up (typically <100 ms).
4. Worker runs `match_sop()` against the inbound message.
5. **If matched:** worker writes back SOP key/label + suggested response, appends an outbound AI ConversationMessage, writes a `sop_matched` event, sets status to `qualified`.
6. **If not matched:** worker auto-escalates — status → `escalated`, `escalated` event with `trigger: auto, reason: no_sop_match`.

### Request lifecycle — a scheduled follow-up

1. `POST /enquiry/{id}/followup` with `delay_minutes`.
2. API persists a `FollowUp` (status=`pending`) + `follow_up_scheduled` event.
3. API enqueues `closira.send_followup(follow_up_id)` with `countdown=delay_minutes * 60`.
4. Celery holds the task in Redis until the countdown elapses.
5. When fired, worker formats the template with `{customer_name}`, appends an outbound AI message, marks the follow-up `sent`, writes a `follow_up_sent` event.

## Tech decisions

### Why Postgres (vs SQLite)?
The brief allowed either. I chose Postgres because:
- **Concurrent writes from API and worker.** SQLite's write locking creates contention; Postgres handles it natively.
- **Native enum types** — cleaner than CHECK constraints; introspectable via `\dT` in `psql`.
- **Realistic substrate.** The real Closira app would never run on SQLite. Building against a production-grade DB exercises edge cases from day one.

Cost: requires Docker. Mitigated by one-command `docker compose up`.

### Why Celery + Redis (vs FastAPI BackgroundTasks)?
The brief explicitly asked me to justify this. BackgroundTasks would be simpler — but it has hard limits:

- Tasks die with the API process. No durability.
- No retries, no dead-letter handling.
- **No scheduled execution.** BackgroundTasks fires immediately, not on a countdown — which `send_followup` specifically needs.

Once I needed a real broker for one task, using the same machinery for `process_enquiry` keeps the pipeline consistent. Bonus: Celery unlocks horizontal worker scaling (`docker compose up --scale worker=N`), `task_acks_late=True` for crash recovery, and per-task retry policies — all configured.

Trade-off: more moving parts. Mitigated by containerization.

### Why structlog (vs stdlib logging)?
- **JSON by default** — meets the brief's "structured logging" requirement.
- **contextvars integration** — enquiry_id / tenant_id / sop_key propagate into every downstream log line automatically.

## Database schema

Four tables, IDs prefixed for at-a-glance type identification (`enq_`, `msg_`, `evt_`, `fup_`):

| Table | Purpose | Notes |
|---|---|---|
| `enquiries` | Root entity per inbound message | `tenant_id` indexed |
| `conversation_messages` | Thread between customer + AI/agent | `direction` + `sender` enums |
| `status_events` | Append-only timeline | `meta` JSON column for arbitrary data |
| `follow_ups` | Scheduled outbound messages | FK to enquiry, has `scheduled_for` |

Migrations live in `backend/alembic/versions/`. The API container runs `alembic upgrade head` on every start.

## Multi-tenancy (stubbed)

Every enquiry stores a `tenant_id` (defaults to env var `DEFAULT_TENANT_ID=tenant_demo`). The column is indexed. In production:
- Auth middleware would pull `tenant_id` from a JWT and inject via dependency.
- Every query would filter by `tenant_id` (enforced via SQLAlchemy event hooks).
- Celery tasks would carry `tenant_id` in args so worker logs are tenant-scoped.

Not built out, but the column exists and the request schema accepts it — the wiring is one well-defined refactor away.

## API endpoints

| Method | Path | Purpose | Status codes |
|---|---|---|---|
| POST | `/enquiry` | Create + enqueue async SOP matching | 202, 422 |
| POST | `/enquiry/{id}/followup` | Schedule outbound follow-up via Celery countdown | 201, 404, 422 |
| POST | `/enquiry/{id}/escalate` | Mark escalated, record reason | 200, 404 |
| GET | `/enquiry/{id}/history` | Full conversation + status timeline + follow-ups | 200, 404 |
| GET | `/health` | DB + Redis liveness | 200 |

**Interactive docs:** <http://localhost:8000/docs> after starting the stack.

## Setup

### Prerequisites
- Docker Desktop (running)
- Git

### Steps

```bash
git clone <repo-url>
cd closira-assignment/backend
cp .env.example .env
docker compose up --build
```

Wait for:

```
api-1     | INFO  [alembic.runtime.migration] Running upgrade  -> 0001_initial, initial schema
api-1     | INFO:     Uvicorn running on http://0.0.0.0:8000
worker-1  | celery@... ready.
```

Verify: <http://localhost:8000/health> should return `{"status":"ok","database":"connected","redis":"connected","version":"0.1.0"}`.

## Testing the API (three options)

### Option 1 — Swagger UI
<http://localhost:8000/docs> — every endpoint has examples and a "Try it out" button.

### Option 2 — `requests.http`
Open `backend/requests.http` in VS Code with the REST Client extension. Click "Send Request" above each block. Covers every endpoint plus error cases.

### Option 3 — Postman
Import `backend/postman_collection.json`. Collection variable `baseUrl` is preset to `http://localhost:8000`. After running a Create, update `enquiryId` and the lifecycle requests work as-is.

## Running the test suite

```bash
docker compose exec api pytest
```

**27 tests** in <1 second:
- SOP matcher unit tests (parameterized across all 5 SOPs, no-match, edge cases, scoring tiebreaker)
- Endpoint integration tests (happy path + 404 + 422 for each endpoint)
- Health and root metadata

Tests use in-memory SQLite and mocked Celery — fully hermetic, no external services needed.

## Trade-offs & known limitations

This is a prototype, not a production system. Conscious gaps:

1. **No auth.** A real deployment needs JWT-based tenant authentication; right now `tenant_id` is trusted from request body or env default.
2. **No rate limiting.** A motivated client could spam `POST /enquiry`.
3. **SOP matcher is naive.** Substring keyword matching, no stemming, no weighting. Real product would use semantic search or an LLM; keyword matching kept the prototype hermetic (no API keys needed to demo).
4. **Follow-up delivery is in-process.** Worker writes the message to the DB but doesn't push to Twilio / Sendgrid. That's the next layer.
5. **At-most-once scheduled tasks.** `task_acks_late=True` covers worker crashes mid-task. If Redis itself loses data, the follow-up is lost. Production would use Redis persistence or RabbitMQ with durable queues.
6. **No metrics / tracing.** Logs only. Prometheus + OpenTelemetry would be the next step.

## Backend file structure

```
backend/
├── app/
│   ├── main.py              — FastAPI app, exception handlers, lifespan
│   ├── config.py            — Pydantic Settings (env-driven)
│   ├── database.py          — SQLAlchemy engine, session, Base
│   ├── celery_app.py        — Celery instance
│   ├── logging_config.py    — structlog JSON setup
│   ├── core/
│   │   └── exceptions.py    — Domain errors (NotFoundError, ...)
│   ├── models/
│   │   └── enquiry.py       — SQLAlchemy ORM models + enums
│   ├── schemas/
│   │   └── enquiry.py       — Pydantic request/response with examples
│   ├── routers/
│   │   ├── enquiry.py       — /enquiry/* endpoints
│   │   └── health.py        — /health
│   ├── services/
│   │   ├── enquiry_service.py — Business logic
│   │   └── sop_matcher.py     — 5 hardcoded SOPs + match function
│   └── workers/
│       └── tasks.py         — Celery tasks (process_enquiry, send_followup)
├── alembic/                 — DB migrations (0001_initial pre-shipped)
├── tests/                   — pytest suite (27 tests)
├── docker-compose.yml       — postgres, redis, api, worker
├── Dockerfile               — Python 3.11-slim
├── requirements.txt
├── pytest.ini
├── requests.http            — REST Client examples for all endpoints
└── postman_collection.json  — Postman v2.1 collection
```

---

# Frontend

React Native mobile dashboard built with **Expo + TypeScript + NativeWind**. Bottom-tab navigation with five screens. See [`frontend/README.md`](frontend/README.md) for the deep dive.

## Screens

| Screen | Purpose |
|---|---|
| **Dashboard** | KPI grid (leads today, missed enquiries, open escalations, follow-ups due), quick actions, recent activity feed |
| **Leads** | All inbound enquiries with status filter chips (All / New / Qualified / Escalated) |
| **Escalations** | Urgency-sorted list (high → medium → low → time) with one-tap Resolve |
| **Follow-ups** | Pending scheduled outbound messages with due-time pill and Mark-done action |
| **Conversation Detail** | Stack screen — customer card, matched SOP banner, AI suggested response, escalation banner (if any), full chat thread, status timeline |

## Tech decisions

### Why NativeWind (vs StyleSheet)?
- Tailwind class names are a more efficient mental model than authoring inline `styles` objects per component.
- All design tokens (`bg-brand`, `text-ink-900`, `text-status-qualified`) live in **one config file**. Rebrand = one-line edit.
- Lower boilerplate, faster iteration.

Trade-off: tiny runtime cost transforming className → style. Negligible at this scale.

### Why Expo (vs bare React Native)?
- Fastest dev path on Windows — no Xcode / Android Studio required.
- Bundles Metro, `@expo/vector-icons`, dev tooling, and hot reload out of the box.
- Demo-friendly: scan QR with **Expo Go** to run on a real phone in seconds, or press `w` to view in browser.

## How the mock data ties to the backend

The frontend doesn't call the backend — per the brief, it uses hardcoded mock JSON. **But the JSON shapes in `frontend/mock/` match `backend/app/schemas/enquiry.py` exactly** — same field names, same enums (`whatsapp`/`email`/`call`, `new`/`qualified`/`escalated`), same timestamp format, same nested structures.

A reviewer can diff `frontend/mock/enquiries.json` against the backend's `GET /enquiry/{id}/history` response and see they share one contract. This is what the brief asks for under "API-readiness thinking" — without burning time on integration the brief explicitly excluded.

## Component library

Fifteen reusable components in `frontend/src/components/` — `Card`, `ChannelBadge`, `StatusPill`, `UrgencyPill`, `StatCard`, `QuickActionButton`, `FilterChip`, `EmptyState`, `ScreenHeader`, `LeadCard`, `EscalationCard`, `FollowUpCard`, `ActivityFeedRow`, `MessageBubble`, `TimelineItem`. Every screen is composed from these — no monolithic screen files.

## Visual design

- **Brand:** indigo `#4F46E5`
- **Channel badges:** WhatsApp (green), Email (blue), Call (amber)
- **Status pills:** New (blue), Qualified (green), Escalated (red)
- **Urgency pills:** High (red), Medium (amber)
- **Neutrals:** `ink-50` through `ink-900` slate scale

All consistent across every screen.

## Quick start

```bash
cd frontend
npm install
npx expo start
```

Press **`w`** to open in browser, or scan QR with Expo Go on your phone. For desktop preview, use Chrome DevTools → "Responsive" mode at **390 × 844**.

## Known limitations

- No real API calls — mock data only, per brief.
- State doesn't persist across reloads (resolved escalations / done follow-ups reset on refresh).
- Quick Action buttons on the Dashboard are decorative (no onPress wired).
- No new-lead creation form, no auth/multi-tenant UI.
- See `frontend/README.md` for the full list.

---

## Author

Amal Raju — submitted for the Closira engineering intern role, 2026-05-23.
