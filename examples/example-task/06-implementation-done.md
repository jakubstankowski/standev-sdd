# Implementation done — PROJ-12

## Summary

Partial refunds from the admin order page: a refund dialog and history in the admin
panel, two endpoints, `Refund` and `RefundLine` tables, a `refund()` method on the
payments gateway, and webhook handling for refund updates. Both non-critical findings
of the second code review (inline error strings, the non-null assertion) were fixed
before this manifest.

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

| Command | Outcome |
|---|---|
| `npm run build -w api && npm run build -w admin` | Passed |
| `npm test -w api -- refunds` | Passed |
| `npm test -w admin -- refund` | Passed |
| Manual refund in Stripe test mode | Not run |

## Deviations

- `listRefunds.ts` merged into `refunds.routes.ts`.

## Additional Implementation

None.

## Open Items

- Human review required before merge (risk `high`).
- Manual refund in Stripe test mode not run.
