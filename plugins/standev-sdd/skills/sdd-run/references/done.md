# Stage 6 — Implementation done

Record what was delivered for the task. This is a **delivery manifest**: it tells a
reviewer, tester or manager what arrived and what did not, without opinions.

You are not reviewing quality, suggesting changes or validating architecture. You are
recording completion.

## Gate

- `02-spec.md`, `03-spec-review.md`, `04-implementation-plan.md` and `05-code-review.md`
  must exist. If any is missing, stop and report which one.
- `spec_review` must not be `FAIL`.
- If `code_review` is `FAIL`, tell the user and ask whether to record delivery anyway.
- A split task gets one manifest covering every part. Each part needs its plan and its code
  review; if a part has no code review yet, stop and name it.
- The code must be the code that was reviewed (core section 7). `HEAD` must hold the same
  code as `candidate` in `task.md` (or the `Reviewed commit` of the latest round in `05`),
  and no file outside the task folder may have uncommitted changes. If not, stop: the
  review and the checks are for other code. Show both SHAs, the files that differ and the
  commits in between (`git log --oneline {candidate}..HEAD`), and name
  `sdd-review-code {task-id}` for a new round. For a split task, every part's latest
  reviewed commit must also be an ancestor of `HEAD` (`git merge-base --is-ancestor`).
- If `checks` is `FAIL`, treat it like a failed code review: tell the user and ask.
- `plan_review` must not be `FAIL` and `plan_approval` must be set (core section 8).

## Steps

1. Find and read the changed files the same way `sdd-review-code` does.
2. Take the outcomes of the checks from the Checks table of the latest round in `05`
   (of every part, for a split task): they were run on the code that is now at `HEAD`, so
   do not run them again. Run only a command from the plan's Verification section that
   the review did not run, and record its actual outcome. A command nobody ran is
   `Not run` — never `Passed`. In chat mode, ask the user for the outcomes and mark each
   as reported by the user.
3. Write the UI test scenarios (below). Every manifest has them.
4. Merge approval (core section 8). Check the latest round of every `05`: has the user
   approved it? For every round without an approval, show the specification coverage and
   the open items you found, and ask the user whether they approve that commit for
   merging. Record an explicit yes in that round of `05` and in `task.md`. A commit still
   without an approval becomes an open item.
5. Write the manifest.

## UI test scenarios

Every manifest carries scenarios a tester follows to click through the UI and confirm the
task works. They are written for a person, not a test runner.

- Write one scenario for every acceptance criterion and every UI-visible requirement in
  `02-spec.md`, plus one for every edge case and UI state the spec names (validation
  errors, permission denied, empty, loading, error with retry).
- Each scenario names what the tester needs before starting: the user role, the data that
  must exist, feature flags, and the starting URL or screen.
- Steps are numbered, one action each, and use the real route, screen, button and field
  labels from the code or the translation files, matched against the mockups in `ui/`.
  Never invent a label; if you cannot find one, describe the control and say so.
- The expected result is something visible on screen: a message, a row, a state, a
  disabled control. For an effect stored elsewhere (an email, an external dashboard), say
  where the tester checks it.
- Result is `Not run` unless someone actually clicked through: `Passed` or `Failed` only
  when you did it yourself with a browser tool and saw it, or the user reports it (mark it
  as reported by the user).
- A task without UI of its own still gets scenarios through the screens where its effect
  shows (a list, a detail page, a status badge). Only when no screen shows the change at
  all, write `No UI path: {reason}` and list how the tester checks it instead.

## Rules

- Do not invent requirements, reinterpret the spec, evaluate correctness, criticise the
  solution or propose improvements.
- Deviations are facts only: renamed, merged, moved.

## Output

Write `{tasks_dir}/{task-id}/06-implementation-done.md`:

```
# Implementation done — {TASK-ID}

## Summary
Short factual description of what was delivered.

## Specification Coverage
| Requirement | Status | Note |
|---|---|---|
(Implemented / Not implemented)

## Files
### Created
### Modified

## Planned Units
| Item from the plan | Part | Status |
|---|---|---|
(Part column only for a split task.)
(Every module, feature, component, route, service, job and migration the plan lists:
Exists / Missing)

## Database
Migrations per database, or "None."

## Tests
| Test from the plan | Status | Run result |
|---|---|---|

## Verification
Commit: {full SHA of HEAD, or "not matched to a commit (chat mode)"}

| Command | Outcome | Where |
|---|---|---|
(Outcome: Passed / Failed / Not run. Where: code review round {n}, CI (link), or this
stage.)

## Deviations
Facts only. If none, write "None."

## Additional Implementation
Anything in the code that is in neither the plan nor the spec, listed as "Additional
implementation not covered by the original documents." If none, write "None."

## UI Test Scenarios
Always present; see "UI test scenarios" above.

### UI-1 — {short title}
- Covers: {acceptance criterion or requirement from 02}
- Preconditions: {role, data, flags, starting URL}
- Steps:
  1. …
- Expected: {what the tester sees}
- Result: Not run

## Merge Approval
| Part | Commit | Approved by | Date |
|---|---|---|---|
(Part column only for a split task. "—" where nobody approved yet.)

## Open Items
Unfinished work and every unresolved finding carried over from the code review (from every
part of a split task, marked with its part). Every commit without a merge approval is an
item; for a `high` risk task it is the first one and reads "Human review required before
merge". Open convention candidates from `05` and the checkpoint are one item: "Convention
candidates K-… — decide with sdd-conventions". If none, write "None."
```

Update `task.md`: `status: done`, `updated`.

## Report to the user

- The Specification Coverage table
- The commit the manifest covers and the Verification table
- The UI test scenario titles with their results
- The Merge Approval table and the Open Items section
- Offer, without doing it unasked, to post a summary comment to the tracker issue when a
  tracker MCP is connected
- Next: `sdd-archive {task-id}` once the work is merged
