# Changelog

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
