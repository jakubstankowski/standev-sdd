# PROJ-12 — Partial refunds from the admin order page

| | |
|---|---|
| **Source** | [PROJ-12](https://shoply.youtrack.cloud/issue/PROJ-12) |
| **Project** | Shoply |
| **Type** | Feature |
| **State** | Open |
| **Priority** | High |
| **Sprint** | Sprint 14 |
| **Assignee** | Jan Kowalski |
| **Reporter** | Anna Nowak |
| **Estimate** | 3d |
| **Created** | 2026-10-10 |
| **Updated** | 2026-10-11 |
| **Fetched** | 2026-10-12 |

> **Flag:** the ticket says refunds above the limit need "a manager", but the admin
> panel has no Manager role — only Support Agent and Support Lead. Not resolved here.

---

Support agents refund customers by logging into Stripe directly. That bypasses our order
history and nobody can tell later who refunded what.

We want a "Refund" action on the order page in the admin panel.

- The agent picks which order lines to refund and how many units of each.
- The panel shows the refund total before confirming.
- After confirming, the refund goes to Stripe and the order page shows it in a refund
  history (date, amount, who did it, status).
- An order can be refunded more than once, but never for more than was paid.
- Refunds above 500 EUR need a manager.

Breakdown ID: 4
Risk: high — human review required before merge
Depends on: 2
PRD sections: Orders → Refunds

## Comments

**Anna Nowak — 2026-10-11 09:14**

Shipping refunds are not part of this, support will keep doing those in Stripe for now.
