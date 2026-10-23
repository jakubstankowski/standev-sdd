# Code review — PROJ-12

## Summary

- Overall result: PASS WITH ISSUES
- Justification: Second review, after the first one (2026-10-19) returned FAIL: remaining
  quantity counted only succeeded refunds, so a refund stuck in `pending` left its units
  refundable and a second refund could exceed what was paid. That is fixed and covered by
  a test, as is the missing webhook test. Every planned file is present and all four
  invariants hold. Two non-critical issues remain.
- Risk: high (human review required before merge)

## Project Invariant Violations

None.

## Conventions Violations

### Critical (must fix before merge)

None.

### Non-Critical (should fix)

- `admin/src/features/orders/refund/RefundDialog.tsx:88` — error messages are inline
  strings; the conventions keep admin copy in `admin/src/i18n/en.json`.

## Specification Coverage

| Requirement | Status | Note |
|---|---|---|
| Refund selected lines up to 500 EUR as Support Agent | Covered | |
| 403 above 500 EUR for Support Agent | Covered | |
| 422 when exceeding remaining units, nothing sent | Covered | Pending lines counted since the fix |
| Idempotent repeat | Covered | |
| 404 for another shop's order | Covered | |
| Refund history with amount, user, date, status | Covered | |
| Audit entry per state change | Covered | |

## Plan Deviations

- `listRefunds.ts` was merged into `refunds.routes.ts` as a ten-line handler.

## Null Safety Issues

- `api/src/modules/orders/refunds/createRefund.ts:41` — `order.paymentIntentId!` is
  asserted after the `order_not_refundable` check on line 37. Correct today, but the
  check and the assertion are four lines apart; narrow the type with the check instead.

## Correctness Issues

None.

## Test Gaps

None.

## Code Smells

None.

## Recommendation

- Merge as-is, after the human review required for a `high` risk task. The non-critical
  issues can go in the same branch.
