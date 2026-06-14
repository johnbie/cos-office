---
type: plan
tags: [personal-site, stripe, commerce, sub-plan, deferred]
created: 2026-06-14
created-at: 2026-06-14T12:38:00-07:00
status: deferred
parent: "[[Personal Site]]"
depends-on: "[[06 Landing Pages]]"
affects: [Personal Site]
estimate-hours: 6-10
---

# 07 Products and Checkout

**Deferred — build when there is an actual product to sell.** One-off products, Stripe hosted Checkout. This stub captures intent; flesh out the fields, products, and prices against the real product when activated.

## What this sub-plan will deliver (sketch)

- **`Products` collection** in Payload — name, description, price, Stripe price/product reference, optional digital asset / entitlement key.
- **Stripe product/price sync** — keep Payload products aligned with Stripe (one-off prices; no subscriptions).
- **Hosted Checkout** — server route that creates a Stripe Checkout session for a product; card data never touches the server (light PCI scope).
- **Success / cancel pages** — post-checkout redirects. *Fulfillment is NOT here* — the webhook (`08`) is the source of truth; success page is informational only.
- A **Buy/Pricing block** for the `06` page engine so products can be placed on landing pages.

## To resolve when activated

- The actual product(s), price(s), and what a purchase grants (digital download, gated content, access key).
- Stripe account + test/live keys (Stripe MCP for test products/events).
- Whether the success page does any optimistic UI before the webhook confirms.

## Reference

- [[Main Plan]]
- [[06 Landing Pages]]
- [[08 Webhook and Fulfillment]]
- Stripe Checkout — https://stripe.com/docs/payments/checkout
