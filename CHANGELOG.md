# Changelog

## 0.1.0 — unreleased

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
