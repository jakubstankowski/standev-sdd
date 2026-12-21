# Example

`example-task/` is one task taken through the whole pipeline, so you can see what each
stage writes before setting anything up. It is a reference, not a template; your own
tasks go in your `tasks_dir`.

The project is fictional: **Shoply**, a multi-tenant shop platform. Its API is Node.js +
TypeScript (Fastify, Prisma, PostgreSQL) in `api/`, and its admin panel is React +
TanStack Query in `admin/`. Payments go through Stripe.

The task, `PROJ-12`, adds partial refunds to the admin order page. It moves money and
cannot be undone, so its risk is `high`: every review repeats that a human must review it
before merge.

## The project's `.sdd/config.yml`

```yaml
sdd_version: 0.3
tasks_dir: docs/tasks
task_id_case: lower
tracker:
  type: youtrack
  project: PROJ
  issue_url: https://shoply.youtrack.cloud/issue/{ISSUE_ID}
context:
  - .sdd/context/role.md
  - .sdd/context/rules.md
  - .sdd/context/conventions.md
source_of_truth:
  - docs/ARCHITECTURE.md
  - docs/decisions/*.md
invariants:
  source: .sdd/context/rules.md
  section: Non-negotiable invariants
language:
  artifacts: en
```

## The project's invariants

From `.sdd/context/rules.md`:

1. **Shop isolation.** Every query is scoped to the `shopId` resolved from the session,
   never to one taken from the request.
2. **Integer money.** Amounts are integers in minor units (cents). No floats.
3. **Payment boundary.** Only `api/src/integrations/payments/` talks to Stripe.
4. **Audit trail.** Every action that moves money writes an audit log entry with the
   acting user.

## Files

| File | Stage | Shows |
|---|---|---|
| `task.md` | every stage | status, risk, review results, the candidate commit and both approvals |
| `00-raw-task.md` | `sdd-fetch-tasks` | the ticket, verbatim, with a flag |
| `02-spec.md` | `sdd-spec` | answered questions recorded as assumptions, invariant impact |
| `03-spec-review.md` | `sdd-review-spec` | PASS WITH ISSUES, invariant table |
| `04-implementation-plan.md` | `sdd-plan` (fullstack) | API contract, integration check, invariant check |
| `04-plan-review.md` | `sdd-review-plan` | spec coverage per plan step, a missing test caught early |
| `05-code-review.md` | `sdd-review-code` | round 2 re-review of a FAIL, earlier blockers, checks, merge approval |
| `06-implementation-done.md` | `sdd-done` | verification on the reviewed commit, merge approval, open items |

Next to the task: `conventions.md` is Shoply's `.sdd/context/conventions.md` with five
numbered rules, and `conventions-log.md` its decision log. Rule `C-5` came from
convention candidate `K-1` in the code review of `PROJ-12`, accepted with
`sdd-conventions` after the task was done.
