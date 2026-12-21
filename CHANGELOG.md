# Changelog

## 0.3.0 — 2026-12-21

### Upgrading from 0.2

1. Everyone who works in the repository updates the skills first (`npx skills add
   jakubstankowski/standev-sdd` again, the plugin manager, or a new `sdd.skill`). A 0.2
   `sdd-review-code` overwrites the review rounds and merge approvals of 0.3.
2. Run `sdd-update`. It adds `checks`, `branch_pattern`, `run` and `sdd_version: 0.3`
   to `.sdd/config.yml` after your yes, and lists what changes for tasks in progress.
3. Optionally run `sdd-conventions` to number the rules in `conventions.md`. Unnumbered
   conventions keep working as guidance.

Task folders need no change. A planned task without a plan review goes to
`sdd-review-plan` next; a later one asks once whether to continue without it. An old
`05` without a Rounds table becomes round 1 of the next review.

### Changes

- Versioning: `sdd_version` in `.sdd/config.yml` records the version a repository was set
  up or updated for. A skill older than that stops instead of changing files. New skill
  `sdd-update` compares the versions, says how to update the skills, and updates the
  config; `sdd-init` writes `sdd_version` and hands an older config to it.
- Numbered project conventions (core section 14). Rules in
  `.sdd/context/conventions.md` sit under `## Rules` as `C-1`, `C-2`… with a rule, reason,
  example, severity (`blocker` or `issue`) and status; numbers are never reused. Plans
  and reviews cite them by number; a violated `blocker` rule fails a code review round.
  Without numbered rules the stages say so and do not block.
- Convention candidates: `sdd-review-code` records patterns no rule covers in a new
  `Convention Candidates` table in `05` (`K-1`, `K-2`…), `sdd-implement` in its
  checkpoint, and `sdd-done` lists open ones. They never block.
- New skill `sdd-conventions`: drafts numbered rules from the code, collects open
  candidates from every task, proposes them, and applies only the rules the user accepts,
  on its own branch, with every decision in `.sdd/conventions-log.md`. A task branch that
  changes the conventions file gets a critical finding; reviews read the rules from
  `base_branch`.
- `sdd-init` writes numbered rules for patterns the code follows consistently.
- New skill `sdd-implement`: implements the approved plan as commits on a task branch
  (`branch_pattern`, default `sdd/{task-id}`), runs the checks after each step, never
  pushes or merges, and replaces an `Implementation checkpoint` in `task.md` with outcome
  `ready`, `continue` or `blocked`. Fix mode fixes only the open blockers of the latest
  failed review round; resume mode continues from the checkpoint. New status
  `implemented`.
- New skill `sdd-run`: a controller that drives one or more tasks through the pipeline,
  runs reviews in fresh subagents where the harness allows, retries the spec, plan and
  code loops within budgets (`run.max_*_rounds`), and stops only for a person's decision,
  a spent budget or a blocker. Stages under `sdd-run` return their questions to it
  instead of asking.
- New skill `sdd-review-plan`: a gate between the plan and the implementation. It writes
  `04-plan-review.md` (spec coverage, executability, invariants with their tests, checks,
  size, risk) with PASS, PASS WITH ISSUES or FAIL, and sets `status: plan_reviewed`. One
  review covers every part of a split task. `sdd-plan` reads it when correcting the plan.
- Two decisions of a person, recorded and never made by an agent (core section 8): plan
  approval (`plan_approval` in `task.md`) and merge approval of one reviewed commit (a line
  and column per round in `05`, `merge_approval` in `task.md`, a table in `06`). A new
  plan clears the plan approval; a new review round starts without a merge approval.
- `sdd-review-code` needs a plan review that is not FAIL and a plan approval, and asks for
  the merge approval after a round that is not FAIL; `sdd-done` asks for any approval
  still missing. Older folders without `plan_review` ask the user once instead of blocking.
- A code review judges one commit. `sdd-review-code` records its full SHA as `candidate`
  in `task.md` and as `Reviewed commit` in `05`, and refuses uncommitted code changes.
- Each run of `sdd-review-code` is a review round. `05` gets a Rounds table and an Earlier
  Blockers table; the mode is `initial`, `re-review` (earlier blockers first, then the
  delta) or `convergence` (after `FAIL` on two different commits: find the common cause,
  maybe go back to the plan). Only shown defects, broken invariants, missing required
  proof and failing checks block.
- Checks are part of every round: the new `checks` config key, otherwise the plan's
  Verification commands, run on the reviewed commit, or a green CI run on the same SHA.
  The result goes to `checks` in `task.md`; a failed check fails the round.
- `sdd-done` stops when the code at `HEAD` differs from the reviewed commit (task
  artifacts excluded) and takes check outcomes from the latest round instead of rerunning.
- Validation checks `candidate` (a full SHA matching `Reviewed commit`) and `checks`.
  Older folders without these keys stay valid.

## 0.2.0 — 2026-11-09

- `sdd-scaffold` is removed. Implement straight from the plan. Older `task.md` files with
  `status: scaffolded` are read as `planned`.
- `sdd-done` always writes UI test scenarios for a manual click-through: one per acceptance
  criterion, edge case and UI state from the spec, with preconditions, numbered steps, the
  expected result, and `Not run` until someone clicks through. Validation fails a manifest
  without the `## UI Test Scenarios` section.

## 0.1.1 — 2026-10-23

- Tasks can be split into parts: `04-implementation-plan-{a,b,…}.md` and
  `05-code-review-{a,b,…}.md`, with one spec, one spec review and one delivery manifest.
  `sdd-plan` proposes a split and waits for a yes; `sdd-review-code` and `sdd-scaffold`
  work one part at a time; `sdd-done` needs a review for every part. `task.md` gets a
  `parts` key, and folders without it are read from the file names.
- README (EN and PL) leads with the six steps that need no PRD, tracker or config file;
  everything else is listed as optional.
- Validation checks split tasks: a review per plan, no unsuffixed file next to parts,
  `parts` matching the files, and `code_review` matching the weakest part.

## 0.1.0 — 2026-10-23

First release as `standev-sdd`, replacing
[sdd-claude-workflow](https://github.com/jakubstankowski/sdd-claude-workflow).

- Slash commands become portable Agent Skills (`sdd-*`) that run in Claude Code, Codex,
  Claude.ai and ChatGPT.
- Task folder location, tracker, context files and project invariants come from
  `.sdd/config.yml` instead of being hard-coded.
- `task.md` records task status; gates read it, and fall back to artifact presence for
  older task folders.
- New project-level stages before the task pipeline: `sdd-project-review` (PASS/FAIL gate
  for the whole PRD) and `sdd-task-breakdown` (PRD → risk-ordered backlog ready to paste
  into a tracker).
- New stages: `sdd-init`, `sdd-fetch-tasks` (one or many tickets from a tracker over MCP,
  or pasted) and `sdd-archive`.
- Task risk levels from the breakdown travel into `task.md`; a `high` task always needs a
  human review before merge.
- `sdd-plan` covers both the single-concern and the fullstack plan, with a sequential
  fallback where parallel subagents are not available.
- `sdd-scaffold` is optional and only runs when called explicitly.
- Stack-specific steps (.NET, Supabase, lerna) moved out of the stages into project
  conventions.
