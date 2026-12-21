# Conventions

How code in Shoply is structured and named. Plans are written in these terms and reviews
check against them. The prose sections are background; the numbered rules under
`## Rules` are what a review enforces. Change the rules with `sdd-conventions`, on a
branch of their own — never inside a task.

## Repository layout

| Path | What | Stack |
|---|---|---|
| `api/` | HTTP API and webhooks | Node.js, TypeScript, Fastify, Prisma, PostgreSQL |
| `admin/` | Admin panel for shop staff | React, TypeScript, TanStack Query |

## Backend

A feature lives in `api/src/modules/{module}/{feature}/`: a route file, a handler, a
repository, and tests next to them. Outside services are reached only through
`api/src/integrations/`.

## Frontend

A feature lives in `admin/src/features/{area}/{feature}/`. Server state goes through
TanStack Query hooks in the feature's `api.ts`.

## Verification

```
npm run lint
npm test
npm run build
```

## Rules

### C-1: Database access goes through the module repository

- Rule: Handlers and routes never call Prisma directly; every query lives in the feature's or module's repository file.
- Why: Shop isolation (invariant 1) is enforced in one place per module.
- Example: `api/src/modules/orders/ordersRepository.ts`
- Severity: blocker
- Status: active

### C-2: Request bodies are validated by the route schema

- Rule: Every route that takes a body declares a JSON schema for it, and the handler trusts no field the schema does not declare.
- Why: Fastify rejects invalid input before the handler runs, so handlers stay free of ad hoc checks.
- Example: `api/src/modules/orders/orderRoutes.ts`
- Severity: blocker
- Status: active

### C-3: Server state lives in TanStack Query

- Rule: Admin components never keep a copy of server data in `useState`; they read it from a query hook and change it through a mutation that invalidates the query.
- Why: Two copies of an order drifted apart in the order list.
- Example: `admin/src/features/orders/api.ts`
- Severity: issue
- Status: active

### C-4: Admin copy lives in the translation file

- Rule: Text shown to staff comes from a key in `admin/src/i18n/en.json`, never from an inline string.
- Why: The admin panel is translated by the support team without code changes.
- Example: `admin/src/features/orders/OrderPage.tsx`
- Severity: issue
- Status: active

### C-5: Nullable values are narrowed, not asserted

- Rule: A value the type system says may be null is narrowed by the check that guards it; no non-null assertion (`!`) after a separate check.
- Why: Code review of PROJ-12 found the same assertion twice; a check four lines away is easy to break.
- Example: `api/src/modules/orders/refunds/createRefund.ts`
- Severity: issue
- Status: active
