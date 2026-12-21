# Stage 3b — Plan review (gate) and plan approval

Check that the implementation plan can be executed and delivers the approved spec, then
ask the user to approve it. Nothing is implemented before the plan is approved
(core section 8).

You are a **reviewer**, not the author of the plan. Do not rewrite the plan. Do not add
requirements. Do not design an alternative solution; report what is wrong with this one.

Run this in a fresh session when you can. A reviewer that wrote the plan tends to approve
it.

## Gate

- `02-spec.md`, `03-spec-review.md` and the plan must exist: `04-implementation-plan.md`,
  or every `04-implementation-plan-{part}.md` of a split task. If any is missing, stop and
  report which one.
- `spec_review` must not be `FAIL`.

One review covers the whole plan, every part of a split task included.

## Inputs

1. `02-spec.md` and `03-spec-review.md` — including the non-critical issues the plan must
   handle
2. The plan, every part of it
3. An earlier `04-plan-review.md`, if there is one: check each of its critical issues
   first
4. `task.md` — risk, dependencies, parts
5. The project invariants (core section 6) and the conventions in the context files
6. The existing code the plan names. Open the files it says it modifies; a file that does
   not exist, or a structure that does not match the plan, is a finding.

## Review criteria

### 1. Spec coverage

Every requirement and acceptance criterion of the spec maps to at least one plan step:
Covered / Partial / Missing. Every plan step traces back to the spec; a step that does not
is an invented requirement.

### 2. Executability

- Steps are ordered by dependency and each one can be verified on its own.
- The Files section matches the steps: no step touches an unlisted file, no listed file is
  unused.
- Paths, modules and names exist in the code or are marked as created.

### 3. Invariants

For each invariant the task touches: the step that enforces it and the test that proves
it. A touched invariant with no enforcing step or no test is a critical issue.

A step that would violate a convention rule with `Severity: blocker` is a critical issue;
one against a rule with `Severity: issue` is non-critical. Cite the rule number (core
section 14). A plan that changes the conventions file is a critical issue: rules change
with `sdd-conventions`, not inside a task. Without numbered conventions, say "No numbered
project conventions" under Non-Critical Issues.

### 4. Tests and checks

- Every acceptance criterion and edge case has a test or a manual check.
- The Verification section names commands that can actually run in this project, or the
  config has `checks` (core section 7). A plan whose code nobody can check is a critical
  issue.

### 5. Size and parts

Can each change be reviewed well in one code review? A plan that is too large to review
gets a non-critical issue proposing a split (core section 3); only `sdd-plan` splits, with
the user's yes. For a split task: each part can be merged on its own, and the merge order
is stated.

### 6. Risk

- Does `risk` in `task.md` match what the plan touches (core section 9)?
- A `high` risk task has an explicit human review step in Verification.

### 7. Spec review follow-up

Every non-critical issue from `03-spec-review.md` is handled in the plan or explicitly
left out with a reason.

## What blocks

`FAIL` only for: a spec requirement with no plan step, a touched invariant without an
enforcing step or test, steps that cannot be executed in this codebase as written, or no
way to check the result. Style, naming preferences and alternative designs never block.

## Output

Write `{tasks_dir}/{task-id}/04-plan-review.md`, using exactly this structure:

```
# Plan review — {TASK-ID}

## Summary

- Overall assessment: PASS / PASS WITH ISSUES / FAIL
- Justification: 2–4 sentences
- Parts reviewed: {a, b, … for a split task, otherwise "single plan"}

## Earlier Critical Issues

| Issue | Status | Evidence |
|---|---|---|

(From an earlier version of this file: Fixed / Still open. Otherwise write "None.")

## Spec Coverage

| Requirement | Plan step | Status |
|---|---|---|

## Findings

### Critical Issues
(Must be fixed in the plan before implementation. If none, write "None.")

### Non-Critical Issues

### Invented or Unsupported Steps

## Project Invariant Check

| Invariant | Enforcing step | Test | Status |
|---|---|---|---|

(Or "No project invariants touched.")

## Risk

- Recorded: low / medium / high
- Assessed: low / medium / high, with the reason

## Recommendation

- Approve the plan / Correct the plan (sdd-plan) / Revisit the spec
```

Write "None." under every empty section. Rewriting this file after the plan changed needs
no question: a new plan always gets a new review.

Update `task.md`: `status: plan_reviewed`, `plan_review: <result>`, `plan_approval: null`,
`updated`. Leave `risk` alone; report a mismatch instead.

## Ask for approval

When the result is not `FAIL`, show the Summary and the critical and non-critical issues,
then ask the user whether they approve the plan for implementation. Record the answer only
as core section 8 says: on an explicit yes, set `plan_approval` in `task.md`. On a no, or
a request to change something, leave it `null` and name `sdd-plan {task-id}`.

On `FAIL`, do not ask: say that implementation is blocked and that the plan goes back to
`sdd-plan`, which reads this review.

## Report to the user

- The Summary
- The Spec Coverage rows that are Partial or Missing
- Every critical issue
- The approval question, or on `FAIL` the way back to `sdd-plan {task-id}`
- Next, once approved: `sdd-implement {task-id}`, then `sdd-review-code {task-id}`
