# Plan review — PROJ-12

## Summary

- Overall assessment: PASS WITH ISSUES
- Justification: Every requirement and edge case of the spec maps to a plan step, all four
  invariants have an enforcing step and a test, and both non-critical issues of the spec
  review are resolved in the Scope. The webhook change has no test of its own. The plan
  fits one reviewable change.
- Parts reviewed: single plan

## Earlier Critical Issues

None.

## Spec Coverage

| Requirement | Plan step | Status |
|---|---|---|
| Refund selected lines up to 500 EUR as Support Agent | Backend logic, `RefundDialog` | Covered |
| 403 above 500 EUR for Support Agent | Backend logic — limit check | Covered |
| 422 when exceeding remaining units, nothing sent | Backend logic — remaining quantities | Covered |
| Idempotent repeat | Backend logic — repeated `idempotencyKey` | Covered |
| 404 for another shop's order | Authorization | Covered |
| Refund history with amount, user, date, status | `RefundHistory`, GET route | Covered |
| Audit entry per state change | Backend logic — audit | Covered |

## Findings

### Critical Issues

None.

### Non-Critical Issues

- **Tests** — backend step 7 extends `stripeWebhook.ts` with `charge.refund.updated`, a
  handler shared with captures (see Risks), but the Tests table has no test for it. Add
  one that also proves captures are unchanged.

### Invented or Unsupported Steps

None.

## Project Invariant Check

| Invariant | Enforcing step | Test | Status |
|---|---|---|---|
| Shop isolation | Load by `(orderId, shopId)` | `refunds.isolation.test.ts` | OK |
| Integer money | `Int` columns, integer sums | `createRefund.test.ts` — odd cent amounts | OK |
| Payment boundary | Only `paymentsGateway.ts` imports `stripe` | existing lint rule | OK |
| Audit trail | Three audit events in `createRefund.ts` | `createRefund.test.ts` — audit | OK |

## Risk

- Recorded: high
- Assessed: high — moves money and cannot be undone

## Recommendation

- Approve the plan
