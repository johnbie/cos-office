# Alfred — Household Chief of Staff module
### Build spec / weekend scope

**Context for the engineer:** The household agent runs on a **dedicated Hermes Agent instance** (Nous Research; Python; self-hosted on DigitalOcean), configured to use the **Anthropic Claude API** as its model provider (Hermes is model-agnostic — point it at Claude for extraction/digest quality) with **PostgreSQL** as the task store. It is a **separate instance from any fund-ops system**, with its own scoped credentials (see §10a). Hermes provides native messaging channels, scheduling, persistent memory, and a skills system, so most of this spec maps to Hermes primitives rather than custom code. The goal of the weekend build is the core capture→digest→loop-close loop. Email, voice, and SMS are explicitly deferred/stretch.

**The one hard external constraint:** US SMS intake (Twilio) requires A2P 10DLC campaign registration, which currently takes ~10–15 days (AT&T review alone 2–4 weeks) and cannot be expedited. **SMS is not in scope for the weekend.** Capture for both spouses ships on Telegram. Start 10DLC brand + campaign registration in parallel on day one so the SMS number can be added ~2 weeks later with no downstream changes.

---

## 1. Architecture (one diagram in words)

```
Telegram "Household" group (Connor + wife + Alfred bot)
        │  text + voice messages
        ▼
[ Intake handler ]  →  raw_messages (audit/replay)
        │
        ▼
[ Claude extraction ]  →  structured task JSON
        │
        ▼
tasks (Postgres)  ──► confirmation card back to Telegram (buttons: Looks right / Edit / Not a task)
        │
        ├──► [ Todoist sync ]              → mirrors tasks + statuses into shared
        │                                    "Household" project = WIFE'S READ/ADD SURFACE
        ├──► [ Nightly digest job, 20:30 ] → Claude digest → Connor DM
        ├──► [ Waiting-On follow-up job ]  → resurfaces stale items
        └──► [ Done handler ]              → completes task in Todoist + posts status (loop close)

Todoist inbound (wife adds or checks off in the app):
  item:added      → same Claude extraction path → tasks
  item:completed  → Done handler (status=done, loop close)

Email intake (household@<domain>, the "Command Center"):
  inbound-parse webhook → body + attachments → Claude (vision reads PDF/photo bills)
  → raw_messages → tasks;  sender allow-list; original document stored + attached to task

Other front doors (same extraction path):
  - Voice notes  (Telegram/Todoist voice → transcription → raw_messages)
  - SMS intake   (Twilio inbound webhook → raw_messages)  [live after 10DLC clears]
```

Everything funnels into one extraction path and one `tasks` table. Adding a channel later = one new intake handler that writes to `raw_messages`; nothing downstream changes.

---

## 2. Data model (PostgreSQL)

```sql
create table raw_messages (
  id           uuid primary key default gen_random_uuid(),
  channel      text not null,              -- 'telegram' | 'sms' | 'todoist' | 'email' | 'voice'
  sender       text not null,              -- 'connor' | 'wife' | raw handle
  body         text not null,
  source_ref   text,                       -- telegram message id, email id, etc.
  received_at  timestamptz not null default now(),
  processed    boolean not null default false,
  task_id      uuid                        -- fk to tasks once extracted
);

create table tasks (
  id            uuid primary key default gen_random_uuid(),
  title         text not null,
  raw_input     text,                       -- original phrasing
  category      text not null,              -- bill|repair|appointment|errand|respond|other
  priority      smallint not null default 2,-- 1 urgent, 2 this week, 3 whenever
  status        text not null default 'inbox', -- inbox|active|waiting_on|done|cancelled
  owner         text,                       -- connor|wife|delegate
  requested_by  text,
  due_date      date,                       -- when to work on it
  deadline      date,                       -- hard cutoff (distinct from due_date)
  amount_cents  integer,                    -- bills only
  vendor        text,
  source_document_url text,                 -- stored original (emailed bill PDF/photo) for approval review
  needs_approval boolean not null default false,
  source        text,                       -- channel it came from
  follow_up_at  timestamptz,                -- for waiting_on resurfacing
  todoist_task_id    text,                  -- mapping to the mirrored Todoist task
  todoist_project_id text,                  -- the shared "Household" project
  created_at    timestamptz not null default now(),
  updated_at    timestamptz not null default now(),
  completed_at  timestamptz
);

create table task_events (
  id          uuid primary key default gen_random_uuid(),
  task_id     uuid not null references tasks(id),
  event_type  text not null,               -- created|confirmed|status_change|approval_requested|approved|done|followup_sent
  payload     jsonb,
  created_at  timestamptz not null default now()
);
```

Keep the taxonomy lean on purpose. Category and priority are set by Claude at extraction, not by anyone filing into folders.

---

## 3. Claude extraction (per inbound message)

Call the Claude API once per new `raw_messages` row. System instruction:

> You convert a household message into a single structured task. Return ONLY valid JSON, no preamble, no markdown fences. Schema:
> `{ "is_task": bool, "title": string, "category": "bill|repair|appointment|errand|respond|other", "priority": 1|2|3, "owner": "connor|wife|delegate", "requested_by": "connor|wife", "due_date": "YYYY-MM-DD|null", "deadline": "YYYY-MM-DD|null", "amount_cents": int|null, "vendor": string|null, "needs_approval": bool, "confidence": 0.0-1.0 }`
> Rules: priority 1 only for real time-pressure (deadline within ~48h or explicitly urgent); default 2. Set `needs_approval` true for anything involving spending over $500, or any legal, medical, insurance, tax, or contractor commitment. `due_date` is when to act; `deadline` is the hard cutoff — leave null if not stated, do not invent dates. If the message is chit-chat with no action, return `is_task: false`. Today's date is provided in the user turn.

Pass the message body plus today's date in the user turn. On `is_task: false`, mark the raw message processed and stop. Otherwise insert the task, set `status='inbox'`, and post a confirmation card.

**Confirmation card (Telegram inline buttons):** show the parsed title, category, priority, due/deadline, and (if a bill) amount + vendor. Buttons: `✓ Looks right` (→ status `active`), `✎ Edit` (→ free-text correction, re-run extraction with the correction appended), `✗ Not a task` (→ cancel). This is the human-in-the-loop guard; Alfred never silently commits a misparse.

---

## 3a. Multi-channel capture & de-duplication

Tasks can be added from Telegram, SMS, and Todoist (email/voice deferred). **One pipeline, many front doors:** every channel writes to `raw_messages` → the same Claude extraction → the same `tasks` table. Origin is stored in `source` and is orthogonal to everything downstream — every task, whatever its origin, is mirrored to Todoist and included in the digest.

**Per-channel confirmation UX (they differ on purpose):**
- **Telegram:** create provisionally, reply with the confirmation card (buttons). Activate on confirm.
- **SMS:** same confirm-then-activate, but no inline buttons — reply asks the sender to reply `Y` to confirm or send a correction. (Live only after 10DLC; see §9 parallel track.)
- **Todoist `item:added`:** the item already exists in her list, so do NOT ask her to confirm inside Todoist. Trust-and-enrich in place — set category, priority, section, optional comment — and optionally notify Connor on Telegram ("Wife added: …").

**Echo-loop prevention (mandatory — this is the failure mode of a mirror + multiple writers):**
Alfred pushes mirror items into Todoist. If `item:added` fires for those pushes, a naive handler will duplicate them and can loop. Defenses, in order:
1. **Mapping-table dedup (primary):** on any inbound `item:added`, if the Todoist item ID already exists as a `todoist_task_id` in `tasks`, treat as update/no-op — never create. Correct whether or not API writes echo.
2. **Recently-pushed suppression set:** cache IDs Alfred just created for a short window and ignore their echo.
3. **Initiator check (secondary):** ignore webhook events attributable to Alfred's own integration; verify current `initiator` semantics against the docs.
The engineer should confirm whether API-originated writes emit webhooks; defenses 1–2 hold either way.

**Cross-channel near-duplicates:** if the wife both says a thing and types it (or Connor Telegrams what she already added), fuzzy-match on title within a short time window and flag as a possible duplicate for Connor to merge — do not auto-merge silently.

---

## 3b. Email intake — the "Household Command Center" address

A dedicated address (e.g. `household@<domain>`) is another front door, same downstream pipeline. Use an inbound-parse service (Mailgun Routes, Postmark inbound, SendGrid Inbound Parse, or Cloudflare Email Routing) that POSTs each received email to an Alfred endpoint → `raw_messages` (channel `email`) → extraction → `tasks` → mirror to Todoist + digest.

**Security (an email address is public — do this):** allow-list senders to Connor's and the wife's addresses; ignore everything else. Because a forwarded bill shows the biller in the `From` line but was forwarded *by* one of them, key the allow-list off the forwarding/envelope sender, not the original `From`.

**Attachments are the point for bills.** Bills arrive as PDFs or photos, not body text. The email handler must:
- extract the body AND any attachments;
- pass PDFs/images to Claude's vision to pull vendor, amount, due date, and payment link (bill-tuned variant of the §3 extraction prompt: strip forwarding cruft, decide bill vs to-do, output the same task JSON with `category='bill'`, `amount_cents`, `vendor`, and `needs_approval` per the thresholds);
- store the original document (e.g. DO Spaces) and set `source_document_url`, and attach it to the mirrored Todoist task — so when Connor approves a payment he opens the actual bill, not a parsed guess.

**Confirmation posture:** no button card over email. Trust-and-create (like the Todoist-origin path), surface the task in Todoist and the digest for review, and send a one-line Telegram ack to Connor ("Captured from email: Austin Energy, $312, due Fri").

**Scope honesty:** plain forwarded to-dos (body text → task) are a small add once inbound-parse is wired. Bill capture with attachment vision + document storage is the richer piece and should be scoped as its own chunk — it's what makes "email bills" actually useful.

---

## 4. Nightly digest job (20:30 local, cron or scheduler)

Query: open tasks (`status in ('active','waiting_on','inbox')`). Pass them to Claude with this instruction, send result to Connor's DM:

> You are Connor's household chief of staff. Given the open tasks below, produce a calm briefing under 150 words: (1) anything truly due today or tomorrow, flagged; (2) bills awaiting action with vendor and amount; (3) waiting-on items now overdue for a nudge; (4) anything the wife added today; (5) exactly one thing Connor can clear tonight in under 10 minutes. Rank by consequence, not volume. If nothing is urgent, say so in one line — never manufacture urgency. Call out anything with needs_approval=true as requiring his explicit sign-off; never imply money was or should be spent autonomously. Tone: a sharp chief of staff briefing a principal — direct, brief, no filler.

(Optional 7:00 morning version with the same prompt, trimmed to "today's 3.")

---

## 5. Waiting-On follow-ups (hourly or daily job)

When a task is set to `status='waiting_on'`, set `follow_up_at = now() + interval '2 days'` (tunable). The job finds `waiting_on` tasks with `follow_up_at <= now()`, DMs Connor ("Still waiting on: <title>. Nudge them?"), logs a `followup_sent` event, and bumps `follow_up_at` forward. Nothing dies after the first message.

---

## 6. Loop close (the point of the whole thing)

When Connor marks a task done (a `✓ Done` button on the task, or a reply), the Done handler:
1. sets `status='done'`, `completed_at=now()`;
2. posts a single clean status line to the shared Household group, e.g. `✅ Dishwasher repair booked — Thu 2:00pm`.

This is what keeps his wife informed without him having to remember to report back. Keep it framed as status, under Connor's account context — not a chatty bot persona. **Alfred never messages third-party vendors autonomously and never executes payments.** Anything actionable with the outside world is drafted for Connor's one-tap approval only.

---

## 6a. Wife-facing surface (Todoist) — the adoption driver

Telegram is a capture pipe, not a readable list. The wife gets a real surface via a shared Todoist "Household" project that mirrors Alfred's tasks and their statuses. **Alfred/Postgres remains the source of truth; Todoist is a projection with a narrow write-back path.** Do NOT attempt full bidirectional field sync.

**Outbound (Alfred → Todoist), the easy half — ship first:**
On task create/update, upsert the mirrored Todoist task via the Todoist API and store `todoist_task_id`. Map Alfred state onto Todoist so sections read as statuses:
- Section = status: `This Week` (active), `Waiting On`, `Bills`, `Done`.
- Todoist priority mirrors Alfred priority; `due_date` maps to the Todoist date.
- On loop-close, complete the Todoist task and optionally post specifics as a task comment (e.g. "booked Thu 2:00pm") so the outcome shows on the item.
This alone gives her a live, always-current, readable list of everything open and where it stands — exactly the ask — and it's one-directional, so it's reliable.

**Inbound (Todoist → Alfred), the harder half — fast-follow:**
Register a Todoist app and subscribe to two webhooks on the Household project:
- `item:completed` → Done handler: set Alfred `status='done'`, fire loop-close.
- `item:added` → run the new item's content through the same Claude extraction path (section 3), then write back the parsed structure (so her quick "call the plumber" becomes a fully categorized Alfred task and re-appears cleanly).

**Field ownership (avoid echo loops):** Alfred is authoritative for the brain fields (category, priority, needs_approval, follow_up_at). On its next push, Alfred re-asserts those. Todoist edits to those fields are not synced back; only `item:added` and `item:completed` are honored inbound. This is the single most important rule for keeping the sync sane.

**Integration gotchas the engineer must handle:**
- Verify the `X-Todoist-Hmac-SHA256` header on every webhook; reject mismatches.
- Deduplicate on `X-Todoist-Delivery-ID` (webhooks can arrive more than once / out of order).
- Handle placeholder IDs: an ID prefixed `tmp-` hasn't synced server-side yet — wait for the real ID before calling the REST endpoint, or the call fails validation.
- Respect the 1,000-requests/15-min token limit; batch pushes, don't sync per-keystroke.
- Use the current unified Todoist API (v1); REST v2 / Sync v9 are deprecated but still functional if the SDK you pick uses them.
- OAuth access tokens don't expire — store securely, implement explicit revocation on disconnect.

**Staging:** Phase 1 = outbound push only (she can READ lists + statuses). Phase 2 = the two inbound webhooks (she can ADD and CHECK OFF). Phase 1 is the cheap half and satisfies the literal request; sequence it into the weekend and let Phase 2 follow.

---

## 7. Approval gates (non-negotiable)

`needs_approval=true` tasks are surfaced separately in the digest and are never auto-actioned. Triggers: spend over $500, or category/flag of legal, medical, insurance, tax, or contractor. This mirrors the household rule Connor is running manually; the system enforces it rather than trusting memory.

---

## 8. Secrets / env

`TELEGRAM_BOT_TOKEN`, `ANTHROPIC_API_KEY`, `DATABASE_URL`, and (deferred) `TRANSCRIPTION_API_KEY`, `MAIL_INBOUND_SECRET`, `TWILIO_*`. Reuse Alfred's existing secret management.

---

## 9. Weekend sequence (MVP line is bold)

**Saturday AM — capture (this is the core win):** Telegram intake handler in the Household group → `raw_messages` → Claude extraction → `tasks` insert → confirmation card. **If only this ships, the product already solves "I forget what she asks."**

**Saturday PM — surface + close:** nightly digest job + Telegram delivery; Done handler posting the status line to the group; Waiting-On follow-up job. **This completes the MVP loop.**

**Sunday AM — wife's read surface (prioritize this over polish):** build the outbound Todoist push (section 6a, Phase 1) so she can open the Todoist app and see every open task and its status. This is the adoption driver — it matters more than voice or email. Then approval gating and category tuning against real messages.

**Sunday PM — test + set expectations:** run a day of real messages through it, tune the two prompts, hand Connor a one-page "how to use."

**What realistically doesn't fit two days, and is a clean fast-follow:** Todoist inbound webhooks (Phase 2 — her adding/completing flowing back), voice-note transcription, and email intake. For email, plain forwarded to-dos are a small add once inbound-parse is wired; bill capture with PDF/photo attachment parsing and document storage (§3b) is the richer piece and should be scoped on its own. Doing the full outbound *and* inbound Todoist sync cleanly makes this closer to a 3-day build than 2 — decide up front whether to extend the scope or launch read-only and add write-back next week.

**Parallel track, start Saturday:** begin Twilio A2P 10DLC brand + campaign registration. Brand approves fast; campaign runs ~10–15 days. The SMS intake handler is a thin add once the number is verified — same `raw_messages` path.

---

## 10. Acceptance criteria (how Connor knows it's done)

- A message in the Household Telegram group produces a task in the DB and a confirmation card within ~10 seconds.
- The confirmation card's three buttons behave correctly (confirm / edit-and-reparse / cancel).
- A voice note is transcribed and produces a task. *(stretch)*
- The 20:30 digest arrives in Connor's DM, is under 150 words, ranks by consequence, names one ≤10-minute task, and flags approval items.
- Marking a task done posts a status line to the shared group.
- Every open task appears in the shared Todoist "Household" project in the correct status section, and updates when Alfred changes it. *(Phase 1)*
- Completing a task in the Todoist app marks it done in Alfred and fires the loop-close; adding a task in Todoist creates a categorized Alfred task. *(Phase 2, fast-follow)*
- A bill forwarded to household@ from an allow-listed address creates a `bill` task with vendor, amount, and due date read from the attachment, with the original document stored and attached for approval. *(fast-follow)*
- A `waiting_on` task resurfaces after its follow-up interval.
- No task involving money or an outside commitment is ever auto-executed; all such items are drafted for approval only.

---

## 10a. Platform & security posture (runs on Hermes Agent — read this)

The household agent runs on **Hermes Agent** (Nous Research; Python; self-hosted), configured to use the **Claude API** as its model provider. Most of this spec maps to Hermes primitives rather than custom code:
- **Channels:** Telegram is native (WhatsApp/Signal/Slack also available); it's the day-one capture surface. SMS still requires Twilio + 10DLC (§6/§9) as an external add.
- **Scheduling:** the nightly digest and Waiting-On follow-ups are Hermes scheduled tasks.
- **Persona + rules:** the "chief of staff" behavior and the approval gates (§7) live in the agent's `SOUL.md`.
- **Persistent memory:** Hermes learns recurring patterns (the wife's phrasing, repeat bills) over time — useful, but must be scoped to the household instance only (see below).
- **Custom skills:** extraction→Postgres, the Todoist sync, and email/bill intake are skills you build and review.
- Hire for **Hermes / Python agent-framework fluency**, not generic backend.

**Security is not optional here** — this touches money (bills) and sits near sensitive fund/LP data. Hermes ships reasonable sandboxing (Docker/container hardening, read-only root, dropped capabilities, user-level skill permissions), but its security documentation is thinner than some alternatives, so your hire owns the hardening. Mandatory controls:
- **Isolate from any fund-ops system.** Run the household agent as its own Hermes instance with **least-privilege, scoped credentials**. It must not hold or reach fund/LP data or secrets. Keep its persistent memory store separate.
- **Govern self-generated skills — the Hermes-specific risk.** Hermes autonomously creates and refines its own skills over time. Any skill that touches money, credentials, or the approval path must be **human-reviewed and pinned** — it must not be self-modified or auto-created without sign-off. Gate skill creation on this instance.
- **Sandbox everything.** Run skills in Hermes' container sandbox; keep the agent off any public workstation and behind proper network controls.
- **Human approval on money/irreversible actions** (already enforced in §7) — the agent drafts, Connor approves; it never pays or messages vendors autonomously.
- **Secrets the model can't exfiltrate.** Keep API keys / OAuth tokens in scoped env/secret storage, not in agent-readable context or memory files.

**Note on the broader Alfred:** if fund-ops Alfred currently runs on a different platform, leave it there — this is a *dedicated* household instance. Replatforming the rest of Alfred is a separate, larger decision and out of scope for this build.

---

## 11. Staffing & timeline note

For a dev fluent in **Hermes / Python agent frameworks**, everything except SMS is realistically **code-complete in ~2 focused days**. Hermes' native channels, scheduling, and memory remove much of the plumbing, so the custom work is: the extraction skill + Postgres task store, the approval rules in `SOUL.md`, and the Todoist and email skills. The core loop (§3–7, Telegram) is roughly a day; the Todoist two-way sync (§6a) and email/attachment intake (§3b) absorb the second. A dev new to Hermes needs ramp time first.

The limits on "2 days" are wall-clock, not effort, and don't compress with dev skill:
- **SMS cannot be live in 2 days** — 10DLC is a ~2-week carrier clock (§9 parallel track).
- **Email** needs domain MX + sender verification on the inbound-parse service; DNS propagation can eat hours.
- **The 20:30 digest** can only be observed at 20:30; prompt tuning against real forwarded bills and real phrasing wants a day of live use.
- **Security hardening + skill governance** (§10a) is real work on Hermes — budget for it, don't assume defaults are safe for a money-touching agent.

So: code-complete-minus-SMS in ~2 days is realistic; "battle-tested and adopted, bills flowing" is a few more days of live tuning; SMS is a separate ~2-week track.

Claude Code is a strong accelerant for the dev building this (it can scaffold the skills and schema), but it's a force-multiplier for a competent engineer, not a substitute — the isolation, secrets, self-generated-skill governance, public email endpoint, and payment-adjacent logic must be done or reviewed by someone who can verify them.

Scope the engagement to the acceptance criteria (§10) as fixed milestones — weekend core, then write-back + email, then post-10DLC SMS — rather than hourly.
