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
| `task.md` | every stage | status, risk and review results |
| `00-raw-task.md` | `sdd-fetch-tasks` | the ticket, verbatim, with a flag |
| `02-spec.md` | `sdd-spec` | answered questions recorded as assumptions, invariant impact |
| `03-spec-review.md` | `sdd-review-spec` | PASS WITH ISSUES, invariant table |
| `04-implementation-plan.md` | `sdd-plan` (fullstack) | API contract, integration check, invariant check |
| `05-code-review.md` | `sdd-review-code` | file:line findings, risk line |
| `06-implementation-done.md` | `sdd-done` | verification actually run, open items |
