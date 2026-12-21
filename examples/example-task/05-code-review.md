# Code review — PROJ-12

## Summary

- Overall result: PASS WITH ISSUES
- Round: 2 (re-review)
- Reviewed commit: 8b1e4d7a0c3f6b9e2d5a8c1f4b7e0d3a6c9f2b5e
- Previous reviewed commit: 3f9c2a7d1b4e6f8a0c2d4e6f8a1b3c5d7e9f1a2b
- Checks: NOT RUN
- Merge approval: Ola Nowak, 2026-10-21
- Justification: Both blockers from round 1 are fixed: remaining quantity now counts
  pending refunds, and the webhook update has a test. Every planned file is present, all
  four invariants hold and the automated checks pass. The manual Stripe check was not run.
  Two non-critical issues remain.
- Risk: high (human review required before merge)

## Rounds

| Round | Mode | Commit | Result | Checks | Date | Merge approval |
|---|---|---|---|---|---|---|
| 1 | initial | `3f9c2a7d1b4e` | FAIL | NOT RUN | 2026-10-19 | — |
| 2 | re-review | `8b1e4d7a0c3f` | PASS WITH ISSUES | NOT RUN | 2026-10-21 | Ola Nowak, 2026-10-21 |

## Earlier Blockers

| Blocker | Round | Status | Evidence |
|---|---|---|---|
| Remaining quantity counted only succeeded refunds, so a pending refund left its units refundable | 1 | Fixed | `createRefund.ts:58` sums `pending` and `succeeded` lines; `createRefund.test.ts` "counts pending refunds" |
| No test for the `charge.refund.updated` webhook | 1 | Fixed | `stripeWebhook.test.ts` added |

## Convergence

Not a convergence round.

## Checks

| Command | Source | Outcome |
|---|---|---|
| `npm run build -w api && npm run build -w admin` | plan | Passed |
| `npm test -w api -- refunds` | plan | Passed |
| `npm test -w admin -- refund` | plan | Passed |
| Manual refund in Stripe test mode | plan | Not run (manual, needs the user) |

## Project Invariant Violations

None.

## Conventions Violations

### Critical (must fix before merge)

None.

### Non-Critical (should fix)

- C-4 — `admin/src/features/orders/refund/RefundDialog.tsx:88` — error messages are
  inline strings instead of keys in `admin/src/i18n/en.json`.

## Convention Candidates

| ID | Proposed rule | Evidence | Severity |
|---|---|---|---|
| K-1 | A value the type system says may be null is narrowed by the check that guards it, never asserted with `!` after the check | `api/src/modules/orders/refunds/createRefund.ts:41`; the same pattern in round 1 at `createRefund.ts:52` | issue |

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
