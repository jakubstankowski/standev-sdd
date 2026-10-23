# standev-sdd

> Spec-driven development for AI coding agents. Small, gated, and stored in your repo.

[Polska wersja](README.pl.md)

standev-sdd takes a task from a raw ticket to merged code through a fixed pipeline:
spec, spec review, plan, code review and a delivery manifest. Every stage writes a
markdown file next to the others in one task folder, and a failed review blocks the next
stage. Before that, it can check a whole PRD and split it into a backlog.

It is a set of [Agent Skills](https://agentskills.io), so the same files run in Claude
Code, Codex, Cursor, GitHub Copilot, Claude.ai and ChatGPT.

## What it does

- **Asks before it writes.** The spec stage lists ambiguous, missing and contradictory
  requirements and waits for your answers. The answers are recorded in the spec.
- **Gates every step.** A spec review that fails blocks planning. A code review checks
  the code against the spec, the plan, your conventions and your invariants.
- **Knows your invariants.** You list the rules that must never break — tenant
  isolation, approval before publishing, how secrets are handled — and every review
  checks each one by name. A violation is always a failure.
- **Tracks risk.** Tasks touching money, customer data or irreversible operations are
  `high` risk, and every later stage repeats that they need a human review before merge.
- **Keeps the record in your repo.** Task folders live where you choose (`docs/tasks`
  by default), so a pull request shows the spec, the plan and the reviews next to the
  code.
- **Fits your tracker.** It fetches tickets from YouTrack, Jira, Linear or GitHub over
  MCP or the CLI, or takes a pasted ticket.

It does not write your code for you in one shot, and it does not replace human review on
risky changes.

## The pipeline

```
PRD ─► sdd-project-review (PASS/FAIL) ─► sdd-task-breakdown ─► tickets in your tracker

sdd-fetch-tasks ─► sdd-spec ─► sdd-review-spec ─► sdd-plan ─► implement
                ─► sdd-review-code ─► sdd-done ─► sdd-archive
```

| Skill | Writes | Purpose |
|---|---|---|
| `sdd-init` | `.sdd/config.yml`, `.sdd/context/*` | Set up the workflow in a repository |
| `sdd-project-review` | `_project/project-review.md` | PASS/FAIL gate for a whole PRD |
| `sdd-task-breakdown` | `_project/task-breakdown.md` | PRD → ordered backlog, ready to paste into the tracker |
| `sdd-fetch-tasks` | `00-raw-task.md`, `task.md` | One or many tickets, verbatim |
| `sdd-spec` | `02-spec.md` | Clarifying questions, then the specification |
| `sdd-review-spec` | `03-spec-review.md` | Gate: does the spec hold up? |
| `sdd-plan` | `04-implementation-plan.md` | Single-concern or fullstack plan |
| `sdd-scaffold` | source files | Optional: everything except the business logic |
| `sdd-review-code` | `05-code-review.md` | Gate: does the code hold up? |
| `sdd-done` | `06-implementation-done.md` | Delivery manifest, verification actually run |
| `sdd-archive` | — | Move finished tasks to `_archive/` |
| `sdd` | any of the above | One entry point that picks the stage; this is the file for ChatGPT and Claude.ai |

The project-level stages are optional. With tickets already in a tracker, start at
`sdd-fetch-tasks`; without a tracker, write `00-raw-task.md` yourself and start at
`sdd-spec`.

## Choose your platform

| You use | Install | Call it |
|---|---|---|
| Claude Code, Codex, Cursor, Copilot | `npx skills add` | `/sdd-spec PROJ-12` |
| Claude Code (plugin) | plugin marketplace | `/standev-sdd:sdd-spec PROJ-12` |
| Codex (plugin) | plugin marketplace | `$sdd-spec PROJ-12` |
| ChatGPT, Claude.ai | upload `sdd.skill` | `Use sdd to write the spec for this task: …` |

### Any coding agent — `npx skills`

From your project root:

```bash
npx skills add jakubstankowski/standev-sdd
```

The installer asks which agents and which skills to install. The skills land in the
project, without a plugin prefix, so Claude Code calls them as `/sdd-spec`. Leave out
`sdd-scaffold` if you do not want it.

### Claude Code — plugin

In a Claude Code session:

```text
/plugin marketplace add jakubstankowski/standev-sdd
/plugin install standev-sdd@standev-sdd
/reload-plugins
```

Plugin skills carry the plugin name: `/standev-sdd:sdd-spec PROJ-12`. For the short
`/sdd-spec`, use `npx skills` instead.

### Codex — plugin

```bash
codex plugin marketplace add jakubstankowski/standev-sdd
codex plugin add standev-sdd@standev-sdd
```

Start a new task in Codex and call `$sdd-spec PROJ-12`, or ask in plain words. Codex
picks the skill from its description; `sdd-scaffold` runs only when called by name.

### ChatGPT and Claude.ai — chat mode

1. [Download `sdd.skill`](https://github.com/jakubstankowski/standev-sdd/releases/latest/download/sdd.skill).
2. ChatGPT: **Skills** → **Create** → **Upload from your computer**, or open
   [chatgpt.com/skills](https://chatgpt.com/skills). Skills are available on the plans
   [listed by OpenAI](https://help.openai.com/en/articles/20001066-skills-in-chatgpt).
3. Claude.ai: turn on **Code execution and file creation** in **Settings** →
   **Capabilities**, then upload the file in **Customize** → **Skills**. Details in
   [Anthropic's guide](https://support.claude.com/en/articles/12512180-use-skills-in-claude).
4. Write: `Use sdd to write the spec for this task:` and paste the ticket.

A chat cannot see your repository. In chat mode the skill asks you to paste what a stage
needs — the ticket, earlier artifacts, the PRD, or a diff for a code review — and returns
each artifact as a markdown block with the path to save it under. Scaffolding needs a
repository and is not available here. For the full pipeline on your files, use Claude
Code or Codex.

## Quick start

In your project, with the skills installed:

```text
/sdd-init
```

`sdd-init` reads your `AGENTS.md`, `CLAUDE.md`, README, manifests and docs, proposes where
tasks go, which tracker you use, and which rules are your invariants, and shows every file
before writing it. Then, per task:

```text
/sdd-fetch-tasks PROJ-12
/sdd-spec PROJ-12
/sdd-review-spec PROJ-12
/sdd-plan PROJ-12
... implement ...
/sdd-review-code PROJ-12
/sdd-done PROJ-12
```

Run the two review stages in a fresh session when you can, and with a model at least as
strong as the one that wrote the artifact. A reviewer that watched the work being done
tends to approve it.

See [`examples/`](examples/) for one task taken through every stage.

## Configuration

`.sdd/config.yml` in your repository root. Every key is optional.

```yaml
tasks_dir: docs/tasks
task_id_case: lower              # proj-12 on disk, PROJ-12 in the artifacts
prd: docs/PRD.md
tracker:
  type: youtrack                 # youtrack | jira | linear | github | paste
  project: PROJ
  issue_url: https://example.youtrack.cloud/issue/{ISSUE_ID}
context:                         # loaded by every stage
  - .sdd/context/role.md
  - .sdd/context/rules.md
  - .sdd/context/conventions.md
source_of_truth:                 # read before spec, review and plan
  - docs/ARCHITECTURE.md
  - docs/decisions/*.md
invariants:                      # checked by name in every review
  source: .sdd/context/rules.md
  section: Non-negotiable invariants
language:
  artifacts: en                  # conversation follows your language
base_branch: main
```

Without the file, the skills use these defaults and suggest `sdd-init`.

## The task folder

```
docs/tasks/proj-12/
├── task.md                     status, risk, dependencies, review results
├── 00-raw-task.md              the ticket, verbatim
├── 02-spec.md
├── 03-spec-review.md
├── 04-implementation-plan.md
├── 05-code-review.md
├── 06-implementation-done.md
└── ui/                         optional screenshots read by sdd-spec
```

There is no `01-`; the numbering is kept so folders from `sdd-claude-workflow` stay valid.
Folders without `task.md` still work: the status is read from the artifacts present.

## How it compares to spec-kit

[GitHub spec-kit](https://github.com/github/spec-kit) is also spec-driven and supports
many coding agents. standev-sdd is smaller and built around review: two PASS/FAIL gates per
task, a PRD gate before the backlog exists, project invariants checked by name in every
review, and risk carried from the breakdown to the merge. It works with the tracker you
already have rather than generating tasks inside the repo.

## Coming from sdd-claude-workflow

`sdd-init` detects an old install. It moves `.claude/context/*` to `.sdd/context/` as
they are, offers to move `.claude/specs/tasks/*` into your `tasks_dir` with `git mv`, and
offers to remove the old `.claude/commands/` and `.claude/workflows/` files.

| Old command | New skill |
|---|---|
| `/spec` | `sdd-spec` |
| `/review-spec` | `sdd-review-spec` |
| `/plan`, `/plan-fullstack` | `sdd-plan` |
| `/scaffold` | `sdd-scaffold` |
| `/code-review` | `sdd-review-code` |
| `/done` | `sdd-done` |

## Repository layout

```text
shared/                     single source: core rules, stages, templates
plugins/standev-sdd/
  .codex-plugin/            Codex plugin manifest
  skills/sdd-*/             built skills: SKILL.md + synced references/ and assets/
.claude-plugin/             Claude Code plugin and marketplace
.agents/plugins/            Codex marketplace
examples/                   one task through every stage
scripts/                    build and validation
tests/
```

## Development

Edit `shared/` and the `SKILL.md` files, never the synced `references/`, `assets/` or
`agents/` folders. Then:

```bash
python scripts/build.py                    # sync shared/ into every skill, build dist/sdd.skill
python scripts/validate.py                 # frontmatter, sync, references, manifests, bundle
python -m unittest discover -s tests -v
```

A `v*` tag builds `sdd.skill` and attaches it to the GitHub release.

## License

MIT. See [LICENSE](LICENSE).
