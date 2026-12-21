# Stage 4 — Implement the approved plan

Turn the approved plan into commits on a task branch. In fix mode, fix the blockers of
the latest failed code review round. You are the **author**: you write code and tests, you
never review or approve your own work.

## Gate

- `02-spec.md` and the plan (`04-implementation-plan.md`, or the part's plan) must exist.
- `plan_review` must not be `FAIL` and `plan_approval` must be set (core section 8). If
  not, stop and name `sdd-review-plan {task-id}`. For an older folder without a
  `plan_review` key, follow core section 8.
- Repository mode only for writing files. In chat mode, give the change as one fenced
  block per file, step by step, ask the user to commit it, and say that no check ran.

For a split task, implement one part per run: the part the user names, otherwise the first
part, in merge order, whose latest code review is missing or `FAIL`. Its plan says which
parts must be merged first; if they are not merged into the base yet, say so and ask
before building on top of them.

## Choose the mode

- **Build** — no code review round exists for this task (or part): implement the plan.
- **Resume** — `task.md` has an `Implementation checkpoint` with outcome `continue`:
  continue from it. Do not redo steps it lists as done, and do not retry approaches it
  lists as failed.
- **Fix** — the latest round in `05` is `FAIL`: fix every blocker that round lists as
  still open, and nothing else. A defect fix comes with a test that fails without it. If
  the round is a convergence round that recommends going back to the plan, stop: that is
  `sdd-plan`'s job, not a patch.

Say which mode and which part before writing code.

## Inputs

1. The context files, conventions and invariants (core sections 2, 6 and 10)
2. `02-spec.md`, the plan, and the non-critical issues of `04-plan-review.md`
3. In fix mode, the latest round of `05`: its blockers, with file and line
4. The `Implementation checkpoint` in `task.md`, if any
5. The existing code the plan names. Read it before changing it.

## Branch

Work on a task branch, never on `base_branch`.

- If the current branch is `base_branch`, create `branch_pattern` from the config
  (default `sdd/{task-id}`, the task ID in folder case) from it and switch to it.
- If you are already on another branch, use it and say which one.
- Uncommitted changes that are not yours stop the stage: ask the user what to do with
  them. Never stash, reset or discard someone else's work.
- Never push, never merge, never rewrite published history. Publishing stays with a
  person or with the harness.

## Steps

1. Follow the plan's implementation steps in order. Each step names its files; touch only
   those, plus the tests the plan lists.
2. After each step, run the fast checks that cover it (core section 7: `checks`, otherwise
   the plan's Verification commands). Fix what you broke before moving on.
3. Commit after each step or small group of steps that builds and passes its checks. The
   subject says what becomes true, in English, at most 72 characters. Add the trailer your
   harness requires for agent commits. No secrets, logs or customer data in commits.
4. Commit the task folder changes (`task.md`) with the last code commit or separately.
5. Before you stop, run every check. Record each outcome honestly: a command not run is
   `Not run`, never `Passed`.

## Stay inside the plan

- Do not add requirements, features, refactors or "while I'm here" fixes. Write them down
  under Remaining work as proposals for the user instead.
- A small, factual deviation (a file merged into another, a helper renamed) is allowed:
  record it under Decisions in the checkpoint, so `sdd-review-code` and `sdd-done` see it.
- If the plan cannot be executed as written — a file or API it relies on does not exist,
  a step contradicts the spec, an invariant cannot be kept — stop with outcome `blocked`.
  Do not design a different solution on your own; the plan goes back to `sdd-plan`.
- After three failed attempts at the same problem (the same failing check, the same error),
  stop with outcome `blocked` and describe what you tried.
- Follow the numbered conventions (core section 14) and cite a rule when a choice rests on
  it. Never edit the conventions file in a task. When you had to choose between two
  patterns the code already has, or wanted a rule that does not exist, record a convention
  candidate in the checkpoint. If there are no numbered conventions, say so once in the
  report.

## Implementation checkpoint

Every run ends by replacing the `## Implementation checkpoint` section in the body of
`task.md` (below the frontmatter), so a fresh session can continue without this
conversation:

```
## Implementation checkpoint

- Outcome: ready / continue / blocked
- Mode: build / resume / fix (round {n})
- Part: {letter, or "single"}
- Branch: {branch}
- Last commit: {full SHA}
- Plan steps done: {e.g. 1–4 of 7}
- Checks: {command — Passed / Failed / Not run, one per line}
- Decisions: {deviations from the plan and why, or "None."}
- Convention candidates: {K-n: proposed rule — evidence, one per line, or "None."}
- Failed approaches: {what did not work and why, or "None."}
- Remaining work: {what is left, or "None."}
- Blocked on: {only for blocked: the decision or fact that is missing, and who can give it}
```

- `ready` — every step done (or every blocker fixed), every check passed, working tree
  clean. Next: `sdd-review-code`.
- `continue` — progress is committed but the work is not finished (the session is running
  out, the task is long). Next: `sdd-implement` again.
- `blocked` — a person or a new plan is needed. Never use `ready` with a failing check.

Keep the checkpoint short and factual. It is public in the repository: no secrets, no
logs, no private conversation.

## Output

- Commits on the task branch.
- `task.md`: `status: implemented` when the outcome is `ready`, otherwise leave `status`
  as it was; `updated`; the checkpoint.

## Report to the user

- The mode, part and branch
- The commits made (short SHA and subject)
- The Checks lines
- Decisions and Remaining work
- Next: `sdd-review-code {task-id}` in a fresh session on `ready`, `sdd-implement
  {task-id}` on `continue`, or what is needed on `blocked`
