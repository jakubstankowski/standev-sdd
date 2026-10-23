# Task Specification — PROJ-12

## Source

[PROJ-12](https://shoply.youtrack.cloud/issue/PROJ-12)

## Goal

Let support staff refund selected order lines from the admin order page. The API
validates the refund against what was paid and what was already refunded, sends it to
Stripe through the payments integration, and records it with the acting user. The order
page shows every refund of the order.

## Context

- API: `api/src/modules/orders/` — new `refunds/` feature; the Stripe call goes through
  `api/src/integrations/payments/`.
- Admin: `admin/src/features/orders/` — order detail page.
- Builds on `PROJ-9` (order lines store `unitPriceCents` and the Stripe `paymentIntentId`).

## Scope

### In scope

- Refund dialog on the order detail page: pick lines and quantities, see the total,
  confirm
- `POST /api/orders/{orderId}/refunds` and `GET /api/orders/{orderId}/refunds`
- `Refund` and `RefundLine` tables
- Refund history on the order page
- Limit: refunds above 500 EUR require the Support Lead role

### Out of scope

- Shipping refunds (ticket comment, 2026-10-11)
- Refunds for payment methods other than Stripe card payments
- Customer notification emails
- Cancelling a refund once sent

## Behavior

1. The agent opens an order and clicks **Refund**. The button is hidden when nothing
   is left to refund.
2. The dialog lists each line with the quantity still refundable
   (`quantity − already refunded`). The agent sets a quantity per line.
3. The dialog shows the refund total, computed from `unitPriceCents × quantity`.
4. On confirm, the admin sends the lines and an idempotency key generated when the
   dialog opened.
5. The API, in one transaction:
   - loads the order scoped to the session's `shopId`; not found → 404
   - checks each quantity against what is still refundable → 422 if exceeded
   - checks the total against the 500 EUR limit and the caller's role → 403
   - creates `Refund` with status `pending` and its `RefundLine`s
   - writes the audit log entry `order.refund.requested`
6. After commit, the API calls the payments integration with the idempotency key.
   Success → status `succeeded`; Stripe error → status `failed` with the provider
   message; both write an audit entry.
7. The dialog closes and the history shows the new refund with its status.

## Data / API

### Storage

- `Refund`: `id`, `shopId`, `orderId`, `amountCents` (int), `status`
  (`pending | succeeded | failed`), `providerRefundId?`, `failureReason?`,
  `idempotencyKey` (unique per shop), `createdByUserId`, `createdAt`
- `RefundLine`: `id`, `refundId`, `orderLineId`, `quantity`, `amountCents` (int)

### Endpoints

| Method | Route | Request | Response | Auth | Scope |
|---|---|---|---|---|---|
| POST | `/api/orders/{orderId}/refunds` | `CreateRefundRequest { idempotencyKey, lines: [{ orderLineId, quantity }] }` | `RefundResponse` | Support Agent, Support Lead | shop |
| GET | `/api/orders/{orderId}/refunds` | — | `RefundResponse[]` | Support Agent, Support Lead | shop |

`RefundResponse { id, amountCents, status, failureReason?, createdBy: { id, name }, createdAt, lines }`

### Types crossing a boundary

- `RefundResponse`, `CreateRefundRequest` — shared with the admin via the generated API
  client

## Invariant impact

| Invariant | How it is respected |
|---|---|
| Shop isolation | The order is loaded by `orderId` and the session `shopId`; a foreign order returns 404 |
| Integer money | All amounts are `*Cents` integers; the total is a sum of integer products |
| Payment boundary | The refund module calls `PaymentsGateway.refund()`; it never imports Stripe |
| Audit trail | `requested`, `succeeded` and `failed` each write an audit entry with the acting user |

## Risk

`high` — moves money and cannot be undone. Human review required before merge.

## UI

- Route: existing `/orders/:orderId`
- Components: `RefundDialog`, `RefundHistory`
- States: dialog submitting (confirm disabled, spinner); API error shown in the dialog;
  history loading, empty ("No refunds yet"), error with retry, loaded
- Primary action in the dialog: **Refund {total}**; secondary: Cancel
- Accessibility: dialog traps focus and returns it to the Refund button; quantity inputs
  have labels with the product name

## Edge Cases

- Quantity 0 on every line → confirm disabled
- Two agents refunding the same line at once → the second request fails with 422 once
  the first commits
- The same request sent twice (double click, retry) → the idempotency key returns the
  existing refund, no second Stripe call
- Stripe times out → refund stays `pending`; shown as "Pending" in the history
- Order without `paymentIntentId` → Refund button hidden; API returns 422

## Dependencies

- `PROJ-9` — order lines with `unitPriceCents` and `paymentIntentId`

## Assumptions

- Q: The ticket says "a manager" approves refunds above 500 EUR, but there is no Manager
  role. A: Support Lead is the manager here; Support Lead can refund any amount, Support
  Agent up to 500 EUR. (Anna Nowak, 2026-10-12)
- Q: Is the 500 EUR limit per refund or per order? A: Per refund. (Anna Nowak,
  2026-10-12)
- All shops use EUR; multi-currency is out of scope.
- `pending` refunds stuck after a timeout are reconciled by the existing Stripe webhook
  handler, which is not changed here.

## Acceptance Criteria

- [ ] A Support Agent can refund selected lines up to 500 EUR in total
- [ ] A Support Agent gets 403 above 500 EUR; a Support Lead does not
- [ ] Refunding more units than remain returns 422 and nothing is sent to Stripe
- [ ] Repeating a request with the same idempotency key creates no second refund
- [ ] An order of another shop returns 404
- [ ] Every refund appears in the history with amount, user, date and status
- [ ] Every refund state change writes an audit entry with the acting user

## Verification

- build: `npm run build -w api && npm run build -w admin`
- tests: `npm test -w api -- refunds && npm test -w admin -- refund`
- manual: refund one line of a test-mode order and check it in the Stripe dashboard
