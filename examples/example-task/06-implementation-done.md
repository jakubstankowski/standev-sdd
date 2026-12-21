# Implementation done — PROJ-12

## Summary

Partial refunds from the admin order page: a refund dialog and history in the admin
panel, two endpoints, `Refund` and `RefundLine` tables, a `refund()` method on the
payments gateway, and webhook handling for refund updates. The two non-critical findings of code review round 2
are open items.

## Specification Coverage

| Requirement | Status | Note |
|---|---|---|
| Refund selected lines up to 500 EUR as Support Agent | Implemented | |
| 403 above 500 EUR for Support Agent | Implemented | |
| 422 when exceeding remaining units, nothing sent | Implemented | Pending lines now counted |
| Idempotent repeat | Implemented | |
| 404 for another shop's order | Implemented | |
| Refund history with amount, user, date, status | Implemented | |
| Audit entry per state change | Implemented | |

## Files

### Created

- `api/prisma/migrations/20261014_add_refunds/migration.sql`
- `api/src/modules/orders/refunds/refunds.routes.ts`
- `api/src/modules/orders/refunds/refunds.schema.ts`
- `api/src/modules/orders/refunds/createRefund.ts`
- `api/src/modules/orders/refunds/refunds.isolation.test.ts`
- `api/src/modules/orders/refunds/createRefund.test.ts`
- `api/src/integrations/payments/stripeWebhook.test.ts`
- `admin/src/features/orders/refund/RefundDialog.tsx`
- `admin/src/features/orders/refund/RefundDialog.test.tsx`
- `admin/src/features/orders/refund/RefundHistory.tsx`
- `admin/src/features/orders/refund/refunds.api.ts`

### Modified

- `api/prisma/schema.prisma`
- `api/src/integrations/payments/paymentsGateway.ts`
- `api/src/integrations/payments/stripeWebhook.ts`
- `admin/src/features/orders/OrderDetailPage.tsx`
- `admin/src/i18n/en.json`

## Planned Units

| Item from the plan | Status |
|---|---|
| Migration `20261014_add_refunds` | Exists |
| `createRefund` | Exists |
| `listRefunds` | Exists — inside `refunds.routes.ts` |
| `PaymentsGateway.refund()` | Exists |
| Webhook `charge.refund.updated` | Exists |
| `RefundDialog` | Exists |
| `RefundHistory` | Exists |
| `useRefunds`, `useCreateRefund` | Exists |

## Database

- `20261014_add_refunds` — `Refund`, `RefundLine`, unique `(shopId, idempotencyKey)`

## Tests

| Test from the plan | Status | Run result |
|---|---|---|
| `refunds.isolation.test.ts` | Exists | Passed |
| `createRefund.test.ts` — remaining quantity | Exists | Passed |
| `createRefund.test.ts` — concurrency | Exists | Passed |
| `createRefund.test.ts` — idempotency | Exists | Passed |
| `createRefund.test.ts` — limit | Exists | Passed |
| `createRefund.test.ts` — audit | Exists | Passed |
| `RefundDialog.test.tsx` | Exists | Passed |
| `stripeWebhook.test.ts` — refund update (added after the first review) | Exists | Passed |

## Verification

Commit: 8b1e4d7a0c3f6b9e2d5a8c1f4b7e0d3a6c9f2b5e

| Command | Outcome | Where |
|---|---|---|
| `npm run build -w api && npm run build -w admin` | Passed | code review round 2 |
| `npm test -w api -- refunds` | Passed | code review round 2 |
| `npm test -w admin -- refund` | Passed | code review round 2 |
| Manual refund in Stripe test mode | Not run | — |

## Deviations

- `listRefunds.ts` merged into `refunds.routes.ts`.

## Additional Implementation

None.

## UI Test Scenarios

### UI-1 — Support Agent refunds selected lines within the limit

- Covers: A Support Agent can refund selected lines up to 500 EUR in total
- Preconditions: signed in as a Support Agent; a paid test-mode order with at least two
  lines, total under 500 EUR; open `/orders/{orderId}`
- Steps:
  1. Click **Refund**.
  2. In the dialog, set the quantity of one line to 1.
  3. Click **Refund {total}**.
- Expected: the dialog closes; the refund history shows a new row with the amount, your
  name, today's date and status "Pending" or "Succeeded"
- Result: Not run

### UI-2 — Support Agent is blocked above 500 EUR

- Covers: A Support Agent gets 403 above 500 EUR; a Support Lead does not
- Preconditions: signed in as a Support Agent; a paid order with lines worth more than
  500 EUR; open `/orders/{orderId}`
- Steps:
  1. Click **Refund**.
  2. Select lines worth more than 500 EUR in total.
  3. Click **Refund {total}**.
  4. Sign in as a Support Lead and repeat steps 1–3 on the same order.
- Expected: as Support Agent, the dialog stays open with the API error and no history row
  is added; as Support Lead, the refund appears in the history
- Result: Not run

### UI-3 — Confirm is disabled with nothing selected

- Covers: edge case "Quantity 0 on every line"
- Preconditions: signed in as a Support Agent; any paid order; open `/orders/{orderId}`
- Steps:
  1. Click **Refund**.
  2. Leave every quantity at 0.
- Expected: the **Refund {total}** button is disabled
- Result: Not run

### UI-4 — Double click creates one refund

- Covers: Repeating a request with the same idempotency key creates no second refund
- Preconditions: signed in as a Support Agent; a paid test-mode order; open
  `/orders/{orderId}`
- Steps:
  1. Click **Refund** and set the quantity of one line to 1.
  2. Double-click **Refund {total}**.
- Expected: the button shows a spinner and is disabled while submitting; the history gets
  exactly one new row; the Stripe dashboard shows one refund
- Result: Not run

### UI-5 — Refund history states

- Covers: Every refund appears in the history with amount, user, date and status
- Preconditions: signed in as a Support Agent; one order without refunds and one with
  refunds
- Steps:
  1. Open `/orders/{orderId}` of the order without refunds.
  2. Open `/orders/{orderId}` of the order with refunds.
  3. With the API stopped, reload the second order.
- Expected: step 1 shows "No refunds yet"; step 2 lists each refund with amount, user,
  date and status; step 3 shows an error with a retry button that reloads the history once
  the API is back
- Result: Not run

### UI-6 — Refund button hidden for an order without payment

- Covers: edge case "Order without `paymentIntentId`"
- Preconditions: signed in as a Support Agent; an order with no recorded payment; open
  `/orders/{orderId}`
- Steps:
  1. Look at the order actions.
- Expected: there is no **Refund** button
- Result: Not run

## Merge Approval

| Commit | Approved by | Date |
|---|---|---|
| `8b1e4d7a0c3f6b9e2d5a8c1f4b7e0d3a6c9f2b5e` | Ola Nowak | 2026-10-21 |

## Open Items

- Manual refund in Stripe test mode not run.
- Code review round 2, non-critical: inline error strings in
  `admin/src/features/orders/refund/RefundDialog.tsx:88` instead of `en.json`.
- Code review round 2, non-critical: non-null assertion on `order.paymentIntentId` in
  `api/src/modules/orders/refunds/createRefund.ts:41`.
- Convention candidates K-1 — decide with sdd-conventions.
