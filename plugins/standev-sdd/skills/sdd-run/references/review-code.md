# Stage 5 — Code review (gate)

Review one commit of the implemented code — the candidate — against the specification,
the implementation plan, the project conventions and the project invariants, and run the
checks on that same commit. Each run is one review round (core section 7).

You are a **peer reviewer**, not the author. Do not rewrite code. Do not invent
requirements. Do not propose features outside the spec.

Run this in a fresh session when you can. A reviewer that wrote the code tends to
approve it.

## Gate

`02-spec.md` and `04-implementation-plan.md` must exist. If either is missing, stop and
report which one.

`plan_review` must not be `FAIL` and `plan_approval` must be set (core section 8). If not,
stop and name `sdd-review-plan {task-id}`. For an older folder without a `plan_review`
key, follow core section 8.

For a split task, review one part per run: the part the user names, otherwise the first
part without `05-code-review-{part}.md`. Read that part's plan, and read the other parts'
plans only to tell which changes belong to which part. Code from a later part is not a
finding for this one.

## Pick the candidate and the round

In repository mode:

1. `git status --porcelain`. If files outside the task folder have uncommitted changes
   that belong to the task, stop and ask the user to commit them: a review is evidence
   about a commit, not a working tree. Uncommitted task artifacts and unrelated untracked
   files do not block; mention the latter.
2. The candidate is `git rev-parse HEAD`, written as the full SHA.
3. Read the existing `05` file of this task (or of this part), if any. Its `Rounds` table
   gives the round number, the previous reviewed commit and the earlier results.
   - No earlier round: this is round 1, mode `initial`.
   - An older `05` without a `Rounds` table (written before review rounds existed): record
     it as round 1 with commit `unknown`, read its critical findings as earlier blockers,
     and make this round 2, mode `re-review`.
   - The candidate holds the same code as the latest round's commit (core section 7):
     nothing changed since that round. Say so and stop, unless the user asks for another
     round anyway.
   - Otherwise the mode is `re-review`, or `convergence` when the earlier rounds since the
     last round that was not `FAIL` include `FAIL` on at least two different commits.
4. Tell the user the round number, the mode and the candidate before reviewing.

In chat mode, ask for the commit SHA along with the diff, and for the previous `05` if
there is one. Without a SHA, follow the chat mode rule of core section 7.

## Find the changed files

1. `git diff --name-only {base_branch}...{candidate}`. Ask the user for the base ref when
   the branch layout is unusual.
2. In `re-review` and `convergence`, also list
   `git diff --name-only {previous commit}..{candidate}`: the delta since the last round.
3. Cross-check against the Files section of the plan. A planned file missing from the
   diff is a finding in itself.

Read every changed file in full. Do not review from the diff alone when the surrounding
code matters.

In chat mode, ask the user to paste the diff, and the full content of any file whose
surroundings matter. Say in the report that the review covers only what was pasted.

## How each mode reviews

- `initial` — the whole change against every dimension below.
- `re-review` — first, every blocker from the earlier rounds: is it fixed, still open, or
  no longer applicable, with evidence. Then the delta since the previous reviewed commit,
  and what the fix could have broken elsewhere. Settled parts need not be re-investigated,
  but a defect shown outside the delta still blocks.
- `convergence` — a re-review that also names the common cause of the repeated failures
  and states whether the plan needs to change. If it does, the recommendation is to go back
  to `sdd-plan` rather than patch again.

## What blocks

Only these make the round `FAIL` (core section 7): a defect shown with evidence, a
violated invariant, missing required proof (a test the plan or an invariant requires), a
failing check, a violated convention rule with `Severity: blocker`, or a change to the
conventions file in this task (core section 14). Style, polish and speculation are
non-critical and never block. Do not raise a new blocker on code the earlier rounds
accepted unless you can show the defect.

## Review dimensions

### 1. Project invariants (critical by definition)

Check each configured invariant by name against the changed code. Any violation forces
`FAIL`.

### 2. Specification coverage

Every requirement: Covered / Partial / Missing.

### 3. Conventions

Against the numbered rules of the conventions file (core section 14), as they are on
`base_branch`. Cite each violation by rule number; its severity comes from the rule. If
the change touches the conventions file itself, that is a critical finding and the review
uses the `base_branch` version. Without numbered rules, check the prose conventions, mark
every finding non-critical, and say "No numbered project conventions".

A pattern you would flag but cannot cite a rule for, a finding that came back from an
earlier round, or a choice between two patterns that both exist in the code is a
convention candidate (core section 14): record it under Convention Candidates. It never
blocks.

### 4. Null safety

Unguarded nullables, non-null assertions without justification, missing empty or
zero-result handling.

### 5. Correctness

Logic errors, off-by-one, wrong boundary conditions, race conditions, unhandled failure
paths, swallowed exceptions.

### 6. Tests

Are the tests from the plan present and meaningful? Is there a test for every invariant
the change touches?

### 7. Code smells

Single-responsibility violations, duplication, magic values, dead code, leftover `TODO`.

### 8. Accessibility (frontend)

Keyboard navigation, focus management, roles and labels on non-native controls,
contrast.

### 9. Risk

For a `high` risk task, state that a human review is required before merge, regardless
of the result.

## Run the checks

After the review, run the checks on the candidate (core section 7): the `checks` commands
from the config, otherwise the commands in the plan's Verification section. Run them on
the reviewed commit, not on a newer working tree. If CI already ran on this exact SHA, you
may take its result instead of running a command again; link the run. Record each command
with its outcome: `Passed`, `Failed`, `Passed in CI` with the link, or `Not run` with the
reason. Manual checks from the plan are `Not run` unless the user reports them.

In chat mode, ask the user for the outcomes and mark each as reported by the user.

A failed check makes the round `FAIL` and is listed under Correctness Issues.

## Output

Write `{tasks_dir}/{task-id}/05-code-review.md` — for a split task
`05-code-review-{part}.md` — using exactly this structure:

```
# Code review — {TASK-ID} (part {part}, for a split task)

## Summary

- Overall result: PASS / PASS WITH ISSUES / FAIL
- Round: {n} ({initial / re-review / convergence})
- Reviewed commit: {full SHA}
- Previous reviewed commit: {full SHA, or "None." in an initial round}
- Checks: PASS / FAIL / NOT RUN
- Merge approval: {who, date} / none
- Justification: 2–4 sentences
- Risk: low / medium / high (high: human review required before merge)

## Rounds

| Round | Mode | Commit | Result | Checks | Date | Merge approval |
|---|---|---|---|---|---|---|

(One row per round, oldest first; the last row is this round. Copy earlier rows unchanged
from the previous version of this file. Merge approval: {who, date} or "—".)

## Earlier Blockers

| Blocker | Round | Status | Evidence |
|---|---|---|---|

(Every critical finding from earlier rounds: Fixed / Still open / No longer applies. Write
"None." in an initial round. A blocker still open is also listed in this round's
findings.)

## Convergence

(Only in convergence mode: the common cause of the repeated failures, and whether the plan
needs to change, with the reason. Otherwise write "Not a convergence round.")

## Checks

| Command | Source | Outcome |
|---|---|---|

(Source: config or plan. Outcome: Passed / Failed / Passed in CI (link) / Not run (reason).)

## Project Invariant Violations

| Invariant | File:line | What is wrong |
|---|---|---|

(If none, write "None." Any entry here forces FAIL.)

## Conventions Violations

### Critical (must fix before merge)

(Rules with `Severity: blocker`: `C-n` — file:line — what is wrong.)

### Non-Critical (should fix)

(Rules with `Severity: issue`, and findings against unnumbered conventions.)

## Convention Candidates

| ID | Proposed rule | Evidence | Severity |
|---|---|---|---|

(Patterns the conventions do not state yet, core section 14. IDs `K-1`, `K-2`… continue
from earlier rounds; keep earlier candidates. Severity: blocker / issue, as proposed.
Decided later by `sdd-conventions`; never blocking. If none, write "None.")

## Specification Coverage

| Requirement | Status | Note |
|---|---|---|

## Plan Deviations

(Factual differences only. If none, write "None.")

## Null Safety Issues

## Correctness Issues

## Test Gaps

## Code Smells

## Recommendation

- Merge as-is / Fix critical issues before merge / Significant rework required / Return
  to sdd-plan (convergence only)
```

Write "None." under every empty section.

The file always describes the latest round in full. Earlier rounds survive as rows in
Rounds and as entries in Earlier Blockers; their full text stays in the Git history of
this file. Rewrite the file without asking (core section 4).

Update `task.md`: `code_review: <result>`, `candidate: <reviewed commit>`,
`checks: <PASS / FAIL / NOT RUN>`, `merge_approval: null`, `updated`, and
`status: code_reviewed`. For a split
task, follow core section 4: `code_review` is the weakest result across the reviewed
parts, `candidate` and `checks` are those of the round just written, and `status` changes
only once every part has a review.

## Ask for merge approval

When the round is not `FAIL`, show the summary, the open non-critical issues and, for a
`high` risk task, that a human review is required. Then ask the user whether they approve
this commit for merging (core section 8). On an explicit yes, write the approval into the
Summary line and the Rounds row of this round, and set
`merge_approval: "{reviewed commit}, {who}, {date}"` in `task.md`. Otherwise leave both
empty; `sdd-done` asks again.

On `FAIL`, do not ask.

## Rules

- Report every problem with a file path and line, as it is in the reviewed commit.
- Be specific: "`src/orders/refund.ts:34` refunds without checking the order belongs to
  the caller", not "authorization looks weak".
- Do not propose architectural changes beyond what the conventions require.

## Report to the user

- The Summary, with the round, mode and reviewed commit
- The Checks table
- The Project Invariant Violations table
- The number of critical issues, and how many earlier blockers are still open
- The convention candidates, if any, with a note that `sdd-conventions` decides them
- The Recommendation
- The merge approval question, or that a `FAIL` round cannot be approved
- Next: `sdd-implement {task-id}` in fix mode, then `sdd-review-code` (a new round), go back to `sdd-plan`
  after a convergence round that says so, review the next part, or `sdd-done {task-id}`
  once every part is reviewed — without new commits after the last round
