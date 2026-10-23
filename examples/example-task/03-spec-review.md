# Spec review — PROJ-12

## Summary

- Overall assessment: PASS WITH ISSUES
- Justification: The spec covers every requirement of the ticket, resolves the "manager"
  contradiction with a recorded answer, and states how each invariant is respected. Two
  gaps remain around the `pending` state and how the limit is checked against earlier
  refunds; neither blocks planning.

## Findings

### Critical Issues

None.

### Non-Critical Issues

- **Behavior, step 6** — the Stripe call happens after commit. The spec does not say what
  the API returns when the call fails: the created refund with status `failed`, or an
  error. The admin dialog behavior depends on it.
- **Assumptions** — "reconciled by the existing Stripe webhook handler" is load-bearing
  for the timeout edge case. The plan should confirm the handler handles refund events,
  or flag it.

### Unclear or Ambiguous Sections

- **Edge Cases** — "the second request fails with 422 once the first commits" does not say
  how concurrent transactions are serialised (row lock, isolation level). Left to the
  plan.

### Invented or Unsupported Requirements

None. The idempotency key is not in the ticket, but it follows from "never for more than
was paid" combined with retries; the spec says so in Edge Cases.

## Docs & Decision Conflicts

None.

## Project Invariant Check

| Invariant | Status | Note |
|---|---|---|
| Shop isolation | OK | Order loaded by `orderId` + session `shopId` |
| Integer money | OK | All amounts are `*Cents` integers |
| Payment boundary | OK | Goes through `PaymentsGateway.refund()` |
| Audit trail | OK | Three audit events, each with the acting user |

## Risk

- Recorded: high
- Assessed: high — moves money and is irreversible

## Assumptions Detected

| Assumption | Stated in the spec |
|---|---|
| Support Lead = "manager" | Yes |
| Limit applies per refund | Yes |
| Single currency (EUR) | Yes |
| Webhook handler reconciles stuck refunds | Yes |
| The admin generates the idempotency key | No — implied by Behavior step 4 only |

## Recommendation

- Proceed as-is. Address the non-critical issues in the plan.
