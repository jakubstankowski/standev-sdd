# standev-sdd

> Spec-driven development for AI coding agents. Small, gated, and stored in your repo.

[Polska wersja](README.pl.md)

## Install

In your project root (Claude Code, Codex, Cursor, Copilot):

```bash
npx skills add jakubstankowski/standev-sdd
```

Or as a plugin:

```text
/plugin marketplace add jakubstankowski/standev-sdd      # Claude Code
/plugin install standev-sdd@standev-sdd
```

```bash
codex plugin marketplace add jakubstankowski/standev-sdd   # Codex
codex plugin add standev-sdd@standev-sdd
```

ChatGPT and Claude.ai: [download `sdd.skill`](https://github.com/jakubstankowski/standev-sdd/releases/latest/download/sdd.skill)
and upload it in Skills. Details for every platform are in
[Choose your platform](#choose-your-platform).

Then put a ticket in `docs/tasks/proj-12/00-raw-task.md` and run `/sdd-spec proj-12`.

---

standev-sdd takes a task from a raw ticket to merged code through a fixed pipeline: a
spec, a plan and the code, each with its own review, then a delivery manifest. Every stage writes a
markdown file next to the others in one task folder, and a failed review blocks the next
stage. Before that, it can check a whole PRD and split it into a backlog.

It is a set of [Agent Skills](https://agentskills.io), so the same files run in Claude
Code, Codex, Cursor, GitHub Copilot, Claude.ai and ChatGPT.

## How it works

```
ticket ─► spec ─► review ─► plan ─► review ─► [you approve the plan]
       ─► implementation ─► code review in rounds ─► [you approve the merge]
       ─► delivery manifest ─► you merge
```

The agent writes the spec, the plan and the code. A separate review checks each of the
three, preferably in a fresh session. A failed review sends the work back to its author
with a list of problems. You make two decisions: you approve the plan before any code is
written, and you approve one specific commit for merge. The skills never push or merge.
Merging is yours.

You can run every step by hand, or type one command, `sdd-run`, which keeps going on its
own and stops only when it needs your decision.

## What's new in 0.3

The full list is in the [CHANGELOG](CHANGELOG.md). In short:

- **Plan review.** `sdd-review-plan` checks the plan before any code exists: does it cover
  the spec, can it be carried out in this codebase, does it have tests. After the review,
  you approve the plan.
- **Implementation.** `sdd-implement` writes the code from the plan on its own branch
  (`sdd/{task-id}` by default) and commits as it goes. After a failed review it fixes only
  what the review found. It ends by leaving a checkpoint in `task.md` that a new session
  can continue from.
- **Code review in rounds.** A review judges one commit and records its SHA. Every new
  run is a new round: it checks the earlier blockers first, then what changed. It runs your
  checks (`checks` in the config) on the same commit, and a failing check means FAIL.
- **Merge approval for one commit.** If the code changes after the approval, the approval
  is gone and a new round is needed. `sdd-done` will not close a task whose code differs
  from the reviewed commit.
- **`sdd-run`.** Takes a task through every step, sends failed reviews back to their
  author within a budget, and stops at your decisions, blocking questions or a blocker.
- **Numbered conventions.** Rules in `conventions.md` get numbers `C-1`, `C-2`… and a
  severity, `blocker` or `issue`. Reviews record candidates for new rules, and
  `sdd-conventions` turns them into rules once you accept them.
- **Version in the config.** `sdd_version` in `.sdd/config.yml` says which version the
  repository is set up for. `sdd-update` updates an older repository; see
  [Updating](#updating).

Existing task folders keep working as they are.

## What it does

- **Asks before it writes.** The spec stage lists ambiguous, missing and contradictory
  requirements and waits for your answers. The answers are recorded in the spec.
- **Gates every step.** A spec review that fails blocks planning. A code review checks
  the code against the spec, the plan, your conventions and your invariants.
- **Leaves two decisions to you.** You approve the reviewed plan before implementation
  and each reviewed commit before merge. The approval is recorded in `task.md` and belongs
  to that plan and that commit: a new plan or new code needs a new one.
- **Reviews a commit, not a branch.** Each code review round judges one commit, runs your
  checks on it and records its SHA. The next round checks the earlier blockers first;
  after two failures in a row it looks for the common cause. `sdd-done` refuses code that
  changed after the review.
- **Learns your conventions.** Coding rules live in `.sdd/context/conventions.md` as
  numbered rules (`C-1`, `C-2`…), each marked `blocker` or `issue`, and reviews cite them
  by number. When a review keeps flagging something no rule covers, it records a
  convention candidate; `sdd-conventions` turns the candidates into rules you accept, on a
  branch of their own. A task never changes the rules its own review uses.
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

## The pipeline: seven steps per task

This is all you need, in a new project or an old one. No PRD, no tracker, no config file:

| # | Skill | Reads | Writes |
|---|---|---|---|
| 1 | `sdd-spec` | `00-raw-task.md` + optional `ui/` screenshots | `02-spec.md` |
| 2 | `sdd-review-spec` | `00` + `02` | `03-spec-review.md` |
| 3 | `sdd-plan` | `02` + `03` | `04-implementation-plan.md` |
| 4 | `sdd-review-plan` | `02` + `03` + `04` | `04-plan-review.md`, then asks you to approve the plan |
| 5 | `sdd-implement` | the approved `04`, or the failed review round | commits on a task branch, a checkpoint in `task.md` |
| 6 | `sdd-review-code` | the commit at `HEAD` + `02` + `04` | `05-code-review.md`: one round per run, with the checks run on that commit |
| 7 | `sdd-done` | source files + every artifact | `06-implementation-done.md`, with UI test scenarios for a manual click-through |

`sdd-plan` can only start when the spec review is not `FAIL`. The code review needs a plan
review that is not `FAIL` and your approval of the plan; the delivery manifest needs the
stages before it. Two steps are yours alone: approving the plan, and approving a reviewed
commit for merge. The skills ask for both and record your answer, never decide it.

### One command: `sdd-run`

`sdd-run proj-12` drives the task through these steps on its own. It runs every review in a
fresh subagent where your agent can start one, sends a failed spec, plan or code review
back to its author, and retries within a budget (`run` in the config). It stops only when
you are needed: blocking questions, a proposed split, plan approval, merge approval, a
spent budget or a blocker. `sdd-run all` works through every open task in dependency
order and reports every stop together.

### Optional extras

Add these when they help; the seven steps work without any of them.

| Skill | Writes | When |
|---|---|---|
| `sdd-fetch-tasks` | `00-raw-task.md`, `task.md` | You keep tickets in YouTrack, Jira, Linear or GitHub, or want to paste one instead of writing the file |
| `sdd-init` | `.sdd/config.yml`, `.sdd/context/*` | You want a different task folder, a tracker, project invariants or written-down conventions |
| `sdd-project-review` | `_project/project-review.md` | A new project starts from a PRD: PASS/FAIL gate for the whole document |
| `sdd-task-breakdown` | `_project/task-breakdown.md` | Split a reviewed PRD into a backlog ready to paste into the tracker |
| `sdd-archive` | — | Move finished tasks to `_archive/` |
| `sdd-conventions` | `.sdd/context/conventions.md`, `.sdd/conventions-log.md` | Draft numbered coding rules from your code, or turn the convention candidates that reviews left into rules you accept |
| `sdd-update` | `.sdd/config.yml` | The repository was set up with an older standev-sdd |
| `sdd` | any of the above | One entry point that picks the stage; this is the file for ChatGPT and Claude.ai |

The full chain, for a project that starts from a PRD:

```
PRD ─► sdd-project-review ─► sdd-task-breakdown ─► tickets ─► sdd-fetch-tasks
    ─► the seven steps ─► sdd-archive
```

## Updating

Update the skills with the command you installed them with, then run `sdd-update` in the
repository. It compares `sdd_version` in `.sdd/config.yml` with the installed skills,
lists the new config keys and what changes for tasks in progress, and writes the config
after your yes. Task folders need no change. Everyone working in the repository should
update the skills: a skill older than the repository's `sdd_version` stops instead of
changing files. What changed in each version is in the [CHANGELOG](CHANGELOG.md).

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
project, without a plugin prefix, so Claude Code calls them as `/sdd-spec`.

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
picks the skill from its description.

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
each artifact as a markdown block with the path to save it under. For the full pipeline on your files, use Claude
Code or Codex.

## Quick start

In any project, with the skills installed, put the ticket text in
`docs/tasks/proj-12/00-raw-task.md` and run:

```text
/sdd-spec proj-12
/sdd-review-spec proj-12
/sdd-plan proj-12
/sdd-review-plan proj-12
/sdd-implement proj-12
/sdd-review-code proj-12
/sdd-done proj-12
```

That is the whole workflow. Without `.sdd/config.yml` the skills use `docs/tasks` and the
defaults below.

When you want more, add it step by step:

- `/sdd-fetch-tasks PROJ-12` writes `00-raw-task.md` from your tracker, or from a ticket
  you paste.
- `/sdd-init` reads your `AGENTS.md`, `CLAUDE.md`, README, manifests and docs, proposes
  where tasks go, which tracker you use and which rules are your invariants, and shows
  every file before writing it.
- `/sdd-project-review` and `/sdd-task-breakdown` turn a PRD into a backlog before the
  first ticket exists.

Run every review stage in a fresh session when you can, and with a model at least as
strong as the one that wrote the artifact. A reviewer that watched the work being done
tends to approve it.

See [`examples/`](examples/) for one task taken through every stage.

## Configuration

`.sdd/config.yml` in your repository root. Every key is optional.

```yaml
sdd_version: 0.3                 # the version this repository is set up for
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
checks:                          # run on the reviewed commit in every round
  - npm run lint
  - npm test
branch_pattern: sdd/{task-id}    # the branch sdd-implement creates
run:                             # correction rounds sdd-run tries before it asks
  max_spec_rounds: 2
  max_plan_rounds: 2
  max_code_rounds: 3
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
├── 04-plan-review.md
├── 05-code-review.md           review rounds, checks, merge approval
├── 06-implementation-done.md
└── ui/                         optional screenshots read by sdd-spec
```

There is no `01-`; the numbering is kept so folders from `sdd-claude-workflow` stay valid.
Folders without `task.md` still work: the status is read from the artifacts present.

A task too large for one reviewable change can be split into parts. `sdd-plan` proposes
the split and waits for your yes; each part then gets its own plan and code review, while
the spec, spec review, plan review and delivery manifest stay single:

```
04-implementation-plan-a.md    05-code-review-a.md
04-implementation-plan-b.md    05-code-review-b.md
```

## How it compares to spec-kit

[GitHub spec-kit](https://github.com/github/spec-kit) is also spec-driven and supports
many coding agents. standev-sdd is smaller and built around review. Every task passes
three PASS/FAIL gates (spec, plan, code), and two decisions stay with a person: plan
approval and merge approval. A PRD has its own gate before the backlog exists. Project
invariants are checked by name in every review, and risk follows the task from the
breakdown to the merge. It works with the tracker you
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
| `/scaffold` | removed; implement from the plan |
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
