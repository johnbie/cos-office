---
type: plan
tags: [personal-site, stripe, webhook, security, sub-plan, deferred]
created: 2026-06-14
created-at: 2026-06-14T12:39:00-07:00
status: deferred
parent: "[[Personal Site]]"
depends-on: "[[07 Products and Checkout]]"
affects: [Personal Site]
estimate-hours: 6-10
---

# 08 Webhook and Fulfillment

**Deferred — build with `07`, when there is a product.** The fulfillment source of truth. This is the security-sensitive heart of commerce: the client redirect is never trusted; the signed webhook is. Gets a `security-review` pass before merge.

## What this sub-plan will deliver (sketch)

- **Stripe webhook endpoint** — receives `checkout.session.completed` / `payment_intent.succeeded`.
- **Signature verification** — verify the Stripe signature on every event; reject unsigned/invalid.
- **Idempotent handlers** — dedupe on Stripe event id so retries/replays never double-fulfill.
- **`Orders` / entitlements collection** — record the purchase, grant the entitlement that `09` gates content against.
- **Secrets server-side** — webhook signing secret + API keys never client-exposed.

## To resolve when activated

- Exact fulfillment action per product (grant download, create entitlement, email a key).
- Failure/replay handling and observability (logging, alerting on signature failures).

## Verification when built

- PR body shows a Stripe test event **triggered and replayed** via the Stripe MCP, proving idempotency.
- Signature verification exercised (a tampered/unsigned event is rejected).
- `security-review` pass recorded.

## Reference

- [[Main Plan]]
- [[07 Products and Checkout]]
- [[09 Auth and Gated Content]]
- Stripe webhooks — https://stripe.com/docs/webhooks
