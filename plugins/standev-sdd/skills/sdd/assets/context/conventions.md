# Conventions

How code in this repository is structured and named. Plans are written in these terms
and reviews check against them. The prose sections are background; the numbered rules
under `## Rules` are what a review enforces. Change the rules with `sdd-conventions`, on a
branch of their own — never inside a task.

## Repository layout

| Path | What | Stack |
|---|---|---|
| {path} | {what lives here} | {stack} |

## {Layer, e.g. Backend}

### Structure

{Where a new feature goes; one example path.}

### Naming

{Files, types, functions, routes.}

### Data access

{How queries and commands are written; projections; transactions.}

### Errors and validation

{Where validation happens; error response shape.}

## {Layer, e.g. Frontend}

### Structure and naming

### Components

### State and data fetching

### Styling

{Tokens, UI library, what is not allowed.}

## Implementation order

{The order a fullstack plan follows, if it differs from the default in `sdd-plan`.}

## Verification

```
{build command}
{test command}
{lint command}
```

## Rules

### C-1: {short name}

- Rule: {one sentence a reviewer can check against a file and line}
- Why: {the reason, or the incident that taught it}
- Example: {a path in this repository that follows it}
- Severity: {blocker or issue}
- Status: active

(Things that are not allowed are rules too. Numbers are never reused; a retired rule keeps
its heading with `Status: retired ({date}: {reason})`.)
