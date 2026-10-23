# Implementation Plan — PROJ-12

## Scope

Partial refunds across the API (`api/src/modules/orders/refunds/`, one migration, the
payments integration) and the admin panel (`admin/src/features/orders/`). Fullstack plan:
the backend and frontend plans were written independently, then checked against each
other.

The two non-critical issues from the spec review are resolved here: a failed Stripe call
returns `201` with `status: "failed"` (the refund record exists either way), and the
existing webhook handler is extended to cover `charge.refund.updated` (backend step 7).

## Backend Plan

### API contract

| Method | Route | Request | Response | Auth | Scope |
|---|---|---|---|---|---|
| POST | `/api/orders/:orderId/refunds` | `CreateRefundRequest` | `201 RefundResponse` | `support_agent`, `support_lead` | shop |
| GET | `/api/orders/:orderId/refunds` | — | `200 RefundResponse[]` | `support_agent`, `support_lead` | shop |

Errors: `404` order not in shop, `422 refund_exceeds_remaining`,
`422 order_not_refundable`, `403 refund_limit_exceeded`.

### Storage

Migration `20261014_add_refunds`: tables `Refund` and `RefundLine` as in the spec;
unique index on `(shopId, idempotencyKey)`; index on `Refund(orderId)`.

### Logic

- `createRefund.ts` — in one transaction: `SELECT … FOR UPDATE` on the order row
  (serialises concurrent refunds, review note on Edge Cases), compute remaining
  quantities from succeeded and pending lines, validate, check the limit, insert, audit.
- After commit: `PaymentsGateway.refund({ paymentIntentId, amountCents, idempotencyKey })`,
  then update status and audit.
- Repeated `idempotencyKey` → return the existing refund with `200`.

### Authorization

`authenticate → requireRole(support_agent | support_lead) → shopId from session → load
order by (orderId, shopId) → logic`.

### Background jobs

None.

### Backend files

| File path | Action | Purpose |
|---|---|---|
| `api/prisma/migrations/20261014_add_refunds/migration.sql` | create | Tables and indexes |
| `api/prisma/schema.prisma` | modify | `Refund`, `RefundLine` models |
| `api/src/modules/orders/refunds/refunds.routes.ts` | create | Routes and role guard |
| `api/src/modules/orders/refunds/refunds.schema.ts` | create | Request/response schemas |
| `api/src/modules/orders/refunds/createRefund.ts` | create | Transaction and validation |
| `api/src/modules/orders/refunds/listRefunds.ts` | create | Projection to `RefundResponse` |
| `api/src/integrations/payments/paymentsGateway.ts` | modify | `refund()` method |
| `api/src/integrations/payments/stripeWebhook.ts` | modify | Handle `charge.refund.updated` |

## Frontend Plan

### Expected contract (derived from the spec)

| Method | Route | Request shape | Response shape | Used by |
|---|---|---|---|---|
| POST | `/api/orders/:orderId/refunds` | `{ idempotencyKey, lines[] }` | `RefundResponse` | `RefundDialog` |
| GET | `/api/orders/:orderId/refunds` | — | `RefundResponse[]` | `RefundHistory` |

### Components and data

| Component / service | File path | Notes |
|---|---|---|
| `RefundDialog` | `admin/src/features/orders/refund/RefundDialog.tsx` | Key from `crypto.randomUUID()` on open |
| `RefundHistory` | `admin/src/features/orders/refund/RefundHistory.tsx` | Loading, empty, error, loaded |
| `useRefunds`, `useCreateRefund` | `admin/src/features/orders/refund/refunds.api.ts` | TanStack Query; invalidates order and refunds on success |
| Order page | `admin/src/features/orders/OrderDetailPage.tsx` | Refund button, history section |

Money is formatted with the existing `formatCents()`; no float arithmetic in the dialog.

## API Contract

| Method | Route | Request | Response | Errors |
|---|---|---|---|---|
| POST | `/api/orders/:orderId/refunds` | `CreateRefundRequest` | `201` / `200` (repeat) `RefundResponse` | 403, 404, 422 |
| GET | `/api/orders/:orderId/refunds` | — | `200 RefundResponse[]` | 404 |

## Integration Check

| Frontend expects | Backend provides | Gap |
|---|---|---|
| `POST` returns the refund on Stripe failure | `201` with `status: "failed"` | None |
| Error codes to show in the dialog | `refund_exceeds_remaining`, `refund_limit_exceeded`, `order_not_refundable` | Frontend maps all three to messages |
| `createdBy.name` in history | Projection joins the user | None |

No integration gaps.

## Invariant Check

| Invariant | Where it is enforced | Test that proves it |
|---|---|---|
| Shop isolation | `createRefund.ts`, `listRefunds.ts` load by `(orderId, shopId)` | `refunds.isolation.test.ts` |
| Integer money | Prisma `Int` columns; totals summed as integers | `createRefund.test.ts` — odd cent amounts |
| Payment boundary | Only `paymentsGateway.ts` imports `stripe` | lint rule `no-restricted-imports` already in place |
| Audit trail | `createRefund.ts` writes three events | `createRefund.test.ts` — audit entries per status |

## Unified Implementation Order

1. Migration and Prisma models
2. Request/response schemas
3. `PaymentsGateway.refund()`
4. `createRefund.ts`, `listRefunds.ts`
5. Routes and role guard
6. Backend tests
7. Webhook handler for `charge.refund.updated`
8. `refunds.api.ts`
9. `RefundHistory`, then `RefundDialog`
10. Order page wiring
11. Manual end-to-end refund in Stripe test mode

## Tests

| Test | Type | What it proves |
|---|---|---|
| `refunds.isolation.test.ts` | integration | Another shop's order returns 404 for both routes |
| `createRefund.test.ts` — remaining quantity | integration | 422 when exceeding, nothing sent to the gateway |
| `createRefund.test.ts` — concurrency | integration | Two parallel requests, one succeeds |
| `createRefund.test.ts` — idempotency | integration | Same key twice → one refund, one gateway call |
| `createRefund.test.ts` — limit | integration | Agent 403 above 50 000 cents, Lead 201 |
| `createRefund.test.ts` — audit | integration | One entry per state change, with the user |
| `RefundDialog.test.tsx` | component | Total, disabled confirm, error message per code |

## Verification

- `npm run build -w api && npm run build -w admin`
- `npm test -w api -- refunds`
- `npm test -w admin -- refund`
- Manual: refund one line of a Stripe test-mode order; check the dashboard and the
  history
- **Human review before merge** — risk `high`

## Risks

- The webhook change touches a handler used by payments; regression risk for captures.
  Keep the change to a new `case` only.
