# Closira Frontend

React Native mobile dashboard for Closira — the customer communication platform's "business owner" view. Built as a take-home for the engineering intern role.

---

## What it does

Gives a small business owner a clear, actionable view of their customer enquiry pipeline:

- **Dashboard** — at-a-glance KPIs (leads today, missed enquiries, open escalations, follow-ups due), quick actions, recent activity feed.
- **Leads** — full list of inbound enquiries across WhatsApp / Email / Call, filterable by status (new / qualified / escalated).
- **Escalations** — urgent items sorted by priority (high → medium → low → time), with one-tap resolve.
- **Follow-ups** — scheduled outbound messages with due times, message preview, and mark-as-done.
- **Conversation Detail** — full enquiry view: customer info, matched SOP, AI-suggested response, escalation reason (if any), full message thread, and status timeline.

---

## Tech stack & decisions

| Layer | Choice | Rationale |
|---|---|---|
| Framework | **Expo (React Native)** | Fastest path on Windows. No Xcode / Android Studio needed to dev or demo. |
| Language | **TypeScript** | Strict typing of API shapes catches contract drift at compile time. |
| Styling | **NativeWind (Tailwind for RN)** | Tailwind class names, consistent spacing scale, theme tokens centralized in `tailwind.config.js`. Lower style-prop boilerplate than StyleSheet. |
| Navigation | **React Navigation** (bottom tabs + native stack) | Industry default. Used a custom `TabItem` composed inside `tabBarIcon` for tighter control of tab bar layout. |
| Icons | **`@expo/vector-icons` (Ionicons)** | Bundled with Expo, tree-shakeable, broad coverage. |
| Data | **Mock JSON files in `/mock`** | Per the brief: frontend evaluation is about UI/UX, not integration. |

### Why NativeWind over StyleSheet?

The brief asked me to justify this. **NativeWind** because:
- Same class-naming mental model across web (Tailwind) and mobile — easier to recruit / onboard.
- Tokens (`bg-brand`, `text-ink-900`, `bg-status-qualifiedBg`) live in one config file. Changing the brand color is a one-line edit.
- Less boilerplate per component than StyleSheet (no separate `styles` object).

Trade-off: every screen pays a tiny runtime cost transforming className → style. Negligible at this scale.

---

## How this connects to the backend

**The two services are not wired up.** Per the brief, the frontend uses hardcoded mock JSON — not real API calls. But:

> **The mock JSON shapes in `/mock` match the backend's Pydantic schemas exactly.**

Open `frontend/mock/enquiries.json` and `backend/app/schemas/enquiry.py` side by side. Every field name, enum value, timestamp format, and nested structure is identical. Channel enums (`whatsapp` | `email` | `call`), status enums (`new` | `qualified` | `escalated` | ...), `messages[]`, `events[]`, `follow_ups[]` — all match the backend's `EnquiryHistory` response.

This was deliberate. The brief specifically calls out:
> *"We will look at this to understand your API-readiness thinking."*

Integrating the frontend with the live backend would be a small change: swap `frontend/src/utils/data.ts` (the only file that imports from `/mock`) for an `axios` / `fetch` client pointing at `http://localhost:8000`. Nothing else changes.

---

## Setup

### Prerequisites
- Node 18+ and npm
- (Optional) Expo Go app on your phone for testing on a real device
- Or just a modern browser (Chrome recommended for DevTools device emulation)

### Run it

```bash
cd frontend
npm install
npx expo start
```

In the Expo terminal:
- Press **`w`** to open in your browser at <http://localhost:8081>
- Or scan the QR code with **Expo Go** on your phone

### Recommended view for desktop browser
Open Chrome DevTools (F12) → click the device icon → switch to **"Responsive"** → set width to **390** and height to **844** (iPhone 14 Pro dimensions). This gives you the actual mobile rendering. Avoid Chrome's preset "iPhone" device profiles — they simulate the home-indicator zone and clip the bottom tab bar.

---

## Screen breakdown

| Screen | File | Notes |
|---|---|---|
| Dashboard | `src/screens/DashboardScreen.tsx` | KPI grid + quick actions + recent activity feed |
| Leads | `src/screens/LeadsScreen.tsx` | Filter chips (All / New / Qualified / Escalated), card list |
| Escalations | `src/screens/EscalationsScreen.tsx` | Urgency-sorted list, per-card Resolve action |
| Follow-ups | `src/screens/FollowUpsScreen.tsx` | Pending list, due-time pill, Mark-done action |
| Conversation Detail | `src/screens/ConversationDetailScreen.tsx` | Customer card + SOP banner + AI summary + escalation banner + chat thread + timeline |

## Component library

All components live in `src/components/`. Each is small, focused, and reusable across screens:

| Component | Purpose |
|---|---|
| `Card` | Base white rounded-corner container |
| `ChannelBadge` | WhatsApp (green) / Email (blue) / Call (amber) pill with icon |
| `StatusPill` | New / Qualified / Escalated / Resolved color-coded pill |
| `UrgencyPill` | High / Medium / Low for escalations |
| `StatCard` | KPI tile (icon + value + label) with accent variants |
| `QuickActionButton` | Brand-colored CTA with icon + label |
| `FilterChip` | Selectable pill for filter UIs |
| `EmptyState` | Icon + title + description for empty lists |
| `ScreenHeader` | Title + subtitle, consistent across all screens |
| `LeadCard` | Lead row (used in Leads screen) |
| `EscalationCard` | Escalation row with Resolve action |
| `FollowUpCard` | Follow-up row with due time + Mark-done |
| `ActivityFeedRow` | Compact row used in Dashboard activity feed |
| `MessageBubble` | Chat-style bubble, inbound/outbound styling |
| `TimelineItem` | Vertical timeline dot + connector + event description |

---

## Folder structure

```
frontend/
├── App.tsx                       Entry, wraps RootNavigator + providers
├── global.css                    Tailwind directives
├── tailwind.config.js            Theme tokens (colors, spacing)
├── babel.config.js               NativeWind preset
├── metro.config.js               NativeWind metro wrapper
├── nativewind-env.d.ts           NativeWind TS types
├── app.json                      Expo config
├── mock/
│   ├── enquiries.json            Shapes match backend EnquiryHistory
│   ├── escalations.json
│   └── dashboard.json
└── src/
    ├── components/               15 reusable components
    ├── screens/                  5 screens
    ├── navigation/               Root stack + tab navigator + types
    ├── theme/                    Color tokens (parallel to Tailwind theme)
    ├── types/                    TS types matching backend schemas
    └── utils/                    Data loader, formatters
```

---

## Design tokens

All colors are defined once in `tailwind.config.js` under `theme.extend.colors`:

- **Brand:** `brand` (`#4F46E5`), `brand-dark`, `brand-light`
- **Channels:** `whatsapp` (green), `email` (blue), `call` (amber) — each with a `Bg` variant
- **Statuses:** `status-new` (blue), `status-qualified` (green), `status-escalated` (red)
- **Urgency:** `urgency-high` (red), `urgency-medium` (amber)
- **Neutrals:** `ink-50` through `ink-900`

Same values are mirrored in `src/theme/tokens.ts` for use in places className doesn't reach (icon colors, inline styles).

---

## Known limitations

This is a UI prototype, not a production client. Conscious gaps:

1. **No real API calls.** Per brief instructions. Mock data only.
2. **State doesn't persist.** Marking a follow-up done or resolving an escalation only persists for the current session — refresh and they reappear. Production would use AsyncStorage / TanStack Query.
3. **Quick Actions are decorative.** The three buttons on the Dashboard (New lead / View escalations / Review follow-ups) don't have onPress handlers wired up — they'd open modals or navigate in production.
4. **No new-lead creation flow.** The brief didn't ask for it, but a real app would have a "+ New Lead" form behind the Quick Action.
5. **No auth / multi-tenant UI.** Tenant ID is hardcoded in the mock data. Production would have a login flow and tenant selector.
6. **No real-time updates.** Mock data is static. Production would use websockets / Server-Sent Events for live updates as enquiries come in.
7. **Limited accessibility audit.** Color contrast looks fine, but I didn't run a full a11y sweep (screen reader labels, focus traps, etc.).

---

## Screenshots

Captured at iPhone 14 Pro Max dimensions in Chrome DevTools responsive mode.

### Dashboard
KPI grid, quick actions, recent activity feed with channel badges and status pills.

![Dashboard](screenshots/dashboard.png)

### Leads
All inbound enquiries with filter chips and matched-SOP labels.

![Leads](screenshots/leads.png)

### Escalations
Urgency-sorted list with per-card Resolve action.

![Escalations](screenshots/escalations.png)

### Follow-ups
Pending scheduled messages with due-time pill and Mark-done action.

![Follow-ups](screenshots/followups.png)

### Conversation Detail
Customer card, SOP match banner, AI summary, full chat thread, status timeline — the visual centerpiece of the product.

![Conversation Detail](screenshots/conversation.png)
