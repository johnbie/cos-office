---
type: plan
tags: [personal-site, auth, gated-content, payload, sub-plan, deferred]
created: 2026-06-14
created-at: 2026-06-14T12:40:00-07:00
status: deferred
parent: "[[Personal Site]]"
depends-on: "[[08 Webhook and Fulfillment]]"
affects: [Personal Site]
estimate-hours: 6-10
---

# 09 Auth and Gated Content

**Deferred — build after `08`.** Frontend auth + accounts, gating purchased content against the entitlements `08` writes. Auth lives in Track B because its only near-term purpose is gating *purchased* content — without a product there is nothing to gate.

## What this sub-plan will deliver (sketch)

- **Frontend auth** — Payload-backed login/signup for site visitors (distinct from admin auth).
- **Account area** — a logged-in user can see their purchases / entitlements.
- **Gating** — content (a page, a download, a post) is shown only to users holding the matching entitlement from `08`'s `Orders`.
- Session handling, password reset, the usual auth hygiene.

## To resolve when activated

- What exactly gets gated (digital downloads, premium posts, a members area).
- Whether accounts are required to purchase, or purchase-then-claim.
- Email provider for auth flows (verification, reset).

## Reference

- [[Main Plan]]
- [[08 Webhook and Fulfillment]]
- Payload auth — https://payloadcms.com/docs/authentication/overview
