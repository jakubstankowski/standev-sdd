# standev-sdd — core rules

Every `sdd-*` skill follows this file before running its stage. It defines where things
live, how a task is identified, which stage may run when, and how to behave when there
is no repository to read.

---

## 1. Pipeline

```
PRD ─► sdd-project-review (PASS/FAIL) ─► sdd-task-breakdown ─► tickets in the tracker
                                                                     │
          ┌──────────────────────────────────────────────────────────┘
          ▼
   sdd-fetch-tasks ─► sdd-spec ─► sdd-review-spec ─► sdd-plan ─► sdd-review-plan
          ─► [plan approval] ─► sdd-implement ─► sdd-review-code (rounds)
          ─► [merge approval] ─► sdd-done ─► merge by a person ─► sdd-archive
```

`[…]` marks a decision only a person makes (section 8). `sdd-run` drives a task through
these stages on its own, with the correction loops, and stops only at a decision, a
blocking question or a spent budget.

Beside the task pipeline, `sdd-conventions` keeps the project's numbered conventions
(section 14): reviews and implementation leave convention candidates, and the user turns
them into rules on a branch of their own.

| Stage | Skill | Reads | Writes |
|---|---|---|---|
| Project review | `sdd-project-review` | the PRD | `{project_dir}/project-review.md` |
| Breakdown | `sdd-task-breakdown` | PRD + passing project review | `{project_dir}/task-breakdown.md` |
| 0. Fetch | `sdd-fetch-tasks` | tracker issue(s) or pasted text | `00-raw-task.md`, `task.md` |
| 1. Spec | `sdd-spec` | `00-raw-task.md` + `ui/` | `02-spec.md` |
| 2. Spec review | `sdd-review-spec` | `00` + `02` | `03-spec-review.md` |
| 3. Plan | `sdd-plan` | `02` + `03` (+ `04-plan-review.md` when correcting) | `04-implementation-plan.md` |
| 3b. Plan review | `sdd-review-plan` | `02` + `03` + `04` + the code it names | `04-plan-review.md`, then the plan approval |
| 4. Implement | `sdd-implement` (or a developer) | the approved `04`, in fix mode the failed round of `05` | commits on a task branch, checkpoint in `task.md` |
| 5. Code review | `sdd-review-code` | the candidate commit + `02` + `04` | `05-code-review.md`, one round per run, with checks and the merge approval |
| 6. Done | `sdd-done` | source + all artifacts + `ui/` | `06-implementation-done.md` with UI test scenarios |
| Archive | `sdd-archive` | `task.md` | moves the folder to `{archive_dir}` |
| Controller | `sdd-run` | `task.md` of each task | runs the stages above until a stop |
| Conventions | `sdd-conventions` | the code, convention candidates in `05` and `task.md`, the log | `.sdd/context/conventions.md`, `.sdd/conventions-log.md`, on its own branch |

There is no `01-`. The numbering is kept from the original template so existing task
folders stay valid.

The project-level stages are optional. A team that already has tickets starts at
`sdd-fetch-tasks`; a team without a tracker starts at `sdd-spec` with a hand-written
`00-raw-task.md`.

---

## 2. Configuration

Read `.sdd/config.yml` from the repository root. If it does not exist, use the defaults
below, tell the user once that `sdd-init` creates the file, and continue.

| Key | Default | Meaning |
|---|---|---|
| `sdd_version` | none | The standev-sdd version the repository was set up or last updated for, as MAJOR.MINOR |
| `tasks_dir` | `docs/tasks` | One folder per task lives here |
| `archive_dir` | `{tasks_dir}/_archive` | Where `sdd-archive` moves finished tasks |
| `project_dir` | `{tasks_dir}/_project` | Project review and breakdown output |
| `prd` | none | Path to the PRD read by the project-level stages |
| `task_id_case` | `lower` | Folder name case: `lower` (`proj-12`) or `upper` (`PROJ-12`) |
| `tracker.type` | `paste` | `youtrack`, `jira`, `linear`, `github` or `paste` |
| `tracker.project` | none | Tracker project key, e.g. `PROJ` |
| `tracker.issue_url` | none | URL pattern with `{ISSUE_ID}`, used in artifacts |
| `context` | see below | Files loaded as permanent context by every stage |
| `source_of_truth` | `[]` | Docs read before spec, review and plan (globs allowed) |
| `invariants` | none | Non-negotiable project rules, see section 6 |
| `language.conversation` | match the user | Language used when talking to the user |
| `language.artifacts` | `en` | Language of every file written under `tasks_dir` |
| `base_branch` | `main` | Base ref for finding changed files |
| `checks` | `[]` | Commands that must pass on the candidate commit (section 7) |
| `branch_pattern` | `sdd/{task-id}` | Branch `sdd-implement` creates when it starts on `base_branch` |
| `run.max_spec_rounds` | `2` | Spec reviews `sdd-run` tries before it stops |
| `run.max_plan_rounds` | `2` | Plan reviews `sdd-run` tries before it stops |
| `run.max_code_rounds` | `3` | Code review rounds `sdd-run` tries before it stops |

Default `context`, in order, skipping files that do not exist:

1. `.sdd/context/role.md`
2. `.sdd/context/rules.md`
3. `.sdd/context/conventions.md`
4. `AGENTS.md`, then `CLAUDE.md` — only when none of the three above exists

Never invent a config value. If a stage needs a value that is missing (for example
`prd` for `sdd-project-review`), ask the user for it.

### Versions

These rules are standev-sdd **0.3**. Before a stage's own steps, compare `sdd_version`
with that, MAJOR.MINOR as numbers:

- Higher: the repository was set up with a newer standev-sdd than these skills, and they
  could damage its files. Stop and ask the user to update the skills; `sdd-update`
  explains how.
- Missing or lower: continue. Older task folders are read as sections 4 and 8 say.
  Mention once per conversation that `sdd-update` brings the repository up to date.

Only `sdd-init` and `sdd-update` write `sdd_version`. In chat mode there is no config;
skip the check.

---

## 3. Task IDs and folders

- The tracker ID keeps its own case in artifacts (`PROJ-12`).
- The folder name follows `task_id_case`: `{tasks_dir}/proj-12/`.
- Accept the ID in any case from the user and normalise it.
- A task without a tracker uses any short slug the user gives (`login-rate-limit`).
- Local breakdown numbers (`1`, `2`, `3`) are never folder names. A folder is created
  only once the tracker has assigned the real ID.

Task folder:

```
{tasks_dir}/{task-id}/
├── task.md                     status and metadata
├── 00-raw-task.md              the ticket, verbatim
├── 02-spec.md
├── 03-spec-review.md
├── 04-implementation-plan.md
├── 04-plan-review.md
├── 05-code-review.md
├── 06-implementation-done.md
└── ui/                         optional screenshots and mockups
```

### Tasks split into parts

A task too large for one reviewable change is delivered in parts, each with its own plan
and code review. Parts are lowercase letters; the spec, spec review and delivery manifest
stay single:

```
02-spec.md
03-spec-review.md
04-implementation-plan-a.md     04-implementation-plan-b.md
04-plan-review.md               covers every part
05-code-review-a.md             05-code-review-b.md
06-implementation-done.md       covers every part
```

- `sdd-plan` proposes a split; it never splits without the user's yes. The user can also
  ask for one.
- A part is a change that can be merged on its own. Its plan says which parts must be
  merged before it.
- `task.md` lists the parts in `parts: [a, b]`. Without that key (older folders), find the
  parts from the file names.
- Wherever this file and the stage files name `04-implementation-plan.md` or
  `05-code-review.md`, a split task uses the part file instead, and a rule about "the plan"
  or "the code review" applies to every part.
- A split task never has an unsuffixed `04-implementation-plan.md` or `05-code-review.md`
  next to the part files. `04-plan-review.md` stays single and covers every part.

---

## 4. Task status — `task.md`

`task.md` starts with YAML frontmatter. Every stage that writes an artifact updates it.
Create it from `assets/task.md` if it does not exist yet.

```yaml
---
id: PROJ-12
title: Short title from the ticket
status: specified
risk: medium
depends_on: [PROJ-10]
parts: []
spec_review: null
plan_review: null
plan_approval: null
code_review: null
candidate: null
checks: null
merge_approval: null
source: https://tracker.example.com/issue/PROJ-12
created: 2026-10-23
updated: 2026-10-23
archived_at: null
---
```

| `status` | Set by | Meaning |
|---|---|---|
| `fetched` | `sdd-fetch-tasks` | `00-raw-task.md` exists |
| `specified` | `sdd-spec` | `02-spec.md` exists |
| `spec_reviewed` | `sdd-review-spec` | `03-spec-review.md` exists; result in `spec_review` |
| `planned` | `sdd-plan` | `04-implementation-plan.md` exists |
| `plan_reviewed` | `sdd-review-plan` | `04-plan-review.md` exists; result in `plan_review` |
| `implemented` | `sdd-implement` | the plan (or the fixes) is committed and its checks pass; checkpoint in `task.md` |
| `code_reviewed` | `sdd-review-code` | `05-code-review.md` exists; result in `code_review` |
| `done` | `sdd-done` | `06-implementation-done.md` exists |
| `archived` | `sdd-archive` | folder moved to `archive_dir` |

`spec_review`, `plan_review` and `code_review` hold `PASS`, `PASS WITH ISSUES` or `FAIL`. For a split task,
`code_review` holds the weakest result across the parts reviewed so far, and `status` moves
to `code_reviewed` only once every part has a code review.
`risk` holds `low`, `medium` or `high` (section 9), or `null` when unknown.
`parts` lists the part letters of a split task, or stays empty.
`candidate` holds the full SHA of the commit the latest code review round judged, or
`null` before the first review and in chat mode without a commit (section 7).
`checks` holds `PASS`, `FAIL` or `NOT RUN` for the checks of that same commit, or `null`
before the first review.
`plan_approval` and `merge_approval` record decisions of a person (section 8), or `null`.
Folders without any of these keys are read as `null`.

**Folders without `task.md`.** Older task folders have no status file. Infer the status
from the highest artifact present, counting part files (`04-implementation-plan-a.md`) as
their stage, and read review results from the `Overall assessment` or `Overall result` line
of each review artifact. Create `task.md` the next time a stage
writes into that folder.

**Legacy `scaffolded` status.** Older folders may carry `status: scaffolded` from the
removed scaffold stage. Treat it as `planned`.

**Re-running a stage.** If the artifact a stage writes already exists, show the user what
would change and ask before overwriting. Rewriting `02-spec.md` makes `03` and later
artifacts stale: set `status` back to `specified`, clear `spec_review`, and tell the user
which artifacts now need to be regenerated. Apply the same rule to every later stage.
`sdd-review-code` is the exception: a new run adds a review round to `05` instead of
overwriting it (section 7), so it does not ask. Under `sdd-run`, an author stage that
corrects its own artifact after a failed review does not ask either.

**The body of `task.md`** below the frontmatter is free text, except the
`## Implementation checkpoint` section, which `sdd-implement` replaces on every run.

---

## 5. Gates

Check the gate before doing any work. A failed gate stops the stage; report which input
is missing or which result blocks it, and name the skill that unblocks it.

| Stage | Requires |
|---|---|
| `sdd-task-breakdown` | `project-review.md` with `Result: PASS` for the current version of the PRD |
| `sdd-spec` | `00-raw-task.md` |
| `sdd-review-spec` | `00-raw-task.md`, `02-spec.md` |
| `sdd-plan` | `02-spec.md`, `03-spec-review.md`, and `spec_review` is not `FAIL` |
| `sdd-review-plan` | `02-spec.md`, `03-spec-review.md`, `04` for every part, and `spec_review` is not `FAIL` |
| `sdd-implement` | `02-spec.md`, `04` (of the part), `plan_review` is not `FAIL`, and `plan_approval` is set (section 8) |
| `sdd-review-code` | `02-spec.md`, `04` (of the part being reviewed), `plan_review` is not `FAIL`, and `plan_approval` is set (section 8) |
| `sdd-done` | `02`, `03`, `04` and `05` for every part, `spec_review` and `plan_review` are not `FAIL`, `plan_approval` is set, and the candidate matches the code (section 7) |
| `sdd-archive` | `status: done` |

For a split task, `sdd-review-code` works on one part at a time: the part the user names,
otherwise the first part that does not have a code review yet. Say which part you picked.

If `code_review` is `FAIL`, `sdd-done` tells the user and asks before recording delivery.
A violated project invariant forces `FAIL` in every review stage.

---

## 6. Project invariants

Invariants are the project's non-negotiable rules — tenant isolation, approval before
publishing, secrets handling, and the like. Every review stage checks each one by name,
and any violation is a critical finding.

`invariants` in the config takes one of two forms:

```yaml
invariants:
  source: CLAUDE.md
  section: Non-negotiable invariants
```

```yaml
invariants:
  - Every query is scoped to the tenant resolved from the session.
  - Nothing is published without a recorded human approval.
```

With `source`, read the named section and treat each list item in it as one invariant.
Review tables get one row per invariant, using a short name for each. When no invariants
are configured, review stages write "No project invariants configured." in place of the
table.

---

## 7. The candidate commit, review rounds and checks

A review or a check is evidence about one commit, never about a branch. A commit that
changes code makes earlier evidence stale.

- **Same code.** Two commits hold the same code when
  `git diff --name-only {a} {b} -- . ':(exclude){tasks_dir}'` is empty: committing task
  artifacts (`05`, `06`, `task.md`) changes no code. The same exclusion applies to
  uncommitted changes.
- **Candidate.** Implementation ends with a commit. `sdd-review-code` reviews the commit
  at `HEAD` and records its full SHA (`git rev-parse HEAD`) as `candidate` in `task.md`
  and as `Reviewed commit` in `05`. Uncommitted code changes stop the review: ask the
  user to commit them first.
- **Rounds.** Every run of `sdd-review-code` is a new round in `05`, numbered from 1. The
  round's mode follows from the earlier rounds of the same file:
  - `initial` — no earlier round: review the whole change;
  - `re-review` — an earlier round exists: first check each earlier blocker, then the
    changes since the previous reviewed commit, then regression risks;
  - `convergence` — the earlier rounds since the last round that was not `FAIL` include
    `FAIL` on at least two different commits: a re-review that also names the common
    cause and says whether the plan has to change.
  A candidate with the same code as the latest round's commit gets no new round unless
  the user asks for it; say that nothing changed since that round.
- **Blockers.** Only these make a round `FAIL`: a defect shown with evidence, a violated
  invariant, missing required proof (a test the plan or an invariant requires), a
  failing check, a violated convention rule with `Severity: blocker`, or a change to the
  conventions file inside the task (section 14). Style, polish and speculation never
  block; they are non-critical.
- **Checks.** The commands in `checks` from the config, otherwise the commands in the
  plan's Verification section, run on the candidate in every round. A green CI run on the
  same SHA counts as run; link it. A command not run is `Not run`, never `Passed`.
  `checks` in `task.md` is `FAIL` if any check failed, `NOT RUN` if any was not run, else
  `PASS`. A failed check makes the round `FAIL`; a check not run does not, but the
  manifest lists it.
- **Matching the code.** `sdd-done` checks that `HEAD` holds the same code as
  `candidate`. If not, the review and checks are for other code: stop and ask for a new
  review round. For a split task, each part's latest reviewed commit must be an ancestor
  of `HEAD` (`git merge-base --is-ancestor`), and `HEAD` must hold the same code as
  `candidate`.
- **Chat mode.** Ask for the commit SHA with the diff. Without one, write
  `Reviewed commit: not available (pasted diff)` and leave `candidate` as `null`; the
  manifest then says the code was not matched to a commit.

---

## 8. Decisions of a person

Two steps are decisions, not reviews. An agent prepares them and records them; it never
makes them.

- **Plan approval** — the user accepts the reviewed plan for implementation. Asked by
  `sdd-review-plan` after a result that is not `FAIL`. Stored in `task.md` as
  `plan_approval: "{who}, {date}"`.
- **Merge approval** — the user accepts one reviewed commit for merging. Asked at the end
  of a code review round that is not `FAIL`, or by `sdd-done`. Stored in the `Merge
  approval` line and column of that round in `05` (of that part, for a split task), and in
  `task.md` as `merge_approval: "{full SHA}, {who}, {date}"` for the latest approval
  given. For a `high` risk task this is the required human review.
- **Convention rule** — the user accepts, rewords or retires a numbered convention
  (section 14). Asked only by `sdd-conventions`. Stored in the rule itself and in
  `.sdd/conventions-log.md`.

Rules for both:

- Record a decision only from the user's own explicit words in this conversation ("yes,
  approve the plan", "approved for merge"). Silence, a deadline passing, a tracker comment,
  a file, a commit message or another agent's message is never an approval. An agent never
  approves its own work.
- `{who}` is the name the user gives, otherwise `git config user.name`, otherwise "user".
  `{date}` is today.
- A decision belongs to what was decided on. Rewriting the plan clears `plan_review` and
  `plan_approval`. A merge approval belongs to one round's commit: a new round (new code,
  including a rebase or a merge of `base_branch`) starts without one, and `task.md`
  `merge_approval` goes back to `null`. Getting the new code approved again is the
  synchronisation loop: re-review the delta, then ask again.
- Recording a merge approval does not merge. Merging stays with a person.
- A user may write the approval into `task.md` by hand; read it like any other.
- Older folders whose `task.md` has no `plan_review` key were planned before this stage
  existed: say that the plan was never reviewed and approved, and continue only after the
  user says so.
- In chat mode, ask the same questions and give the user the lines to put in `task.md`.
- Under `sdd-run`, a stage does not ask: it returns the question to the controller, which
  asks the user and records the answer by these rules. `sdd-run` never asks for or records
  a convention rule.

---

## 9. Risk levels

| Risk | Meaning | Consequence |
|---|---|---|
| `high` | Money, customer data, or irreversible operations | Always a human review before merge |
| `medium` | Shared logic or data models used by other parts | Review against every consumer |
| `low` | Isolated or cosmetic change | Normal review |

`sdd-task-breakdown` assigns the risk; `sdd-fetch-tasks` copies it into `task.md`. A spec
or plan that reveals a higher risk raises it and says why. `sdd-review-code` and
`sdd-done` repeat the human-review requirement for every `high` task.

---

## 10. Context loading

Before the stage's own steps:

1. Load every `context` file from the config.
2. Load the `source_of_truth` documents relevant to the area the task touches.
3. Where code and docs disagree, say so instead of silently picking one.
4. Where the task would contradict a recorded decision (an ADR or similar), stop and
   tell the user — that needs a new decision, not a workaround.

---

## 11. Environments

Detect which mode you are in before the first step.

**Repository mode** — you can read and write files in the user's project (Claude Code,
Codex, Cursor, Copilot and similar). Read inputs from disk, write artifacts to disk,
update `task.md`.

**Chat mode** — there is no project on disk (Claude.ai, ChatGPT, or a coding tool opened
outside a repository). Then:

- Ask the user to paste each input the stage needs: the ticket, earlier artifacts, the
  PRD, or the diff for a code review.
- Never claim to have read a file you were not given.
- Return each artifact as one fenced markdown block headed by its file name, and tell the
  user where to save it (`{tasks_dir}/{task-id}/02-spec.md`).
- Skip `task.md` updates; mention the status the task would move to.

---

## 12. Language

- Talk to the user in `language.conversation`; by default, the language they write in.
- Write artifacts in `language.artifacts`; by default, English.
- Keep tracker IDs, file names, code identifiers and quoted ticket text unchanged.
- Quote ticket text verbatim; never translate it.

---

## 13. Working rules

- Do not invent requirements. Every statement in an artifact traces back to an input.
- List assumptions explicitly; never bury them in prose.
- Reviewers report; they do not fix. Authors write; they do not grade themselves.
- Never record a command as passing unless you ran it and saw it pass.
- Finish a stage by telling the user what was written, the new status, and the next skill
  to run.

---

## 14. Conventions

`.sdd/context/conventions.md` says how code in this project is written. It is a context
file (section 2): plans are written in its terms and reviews check against it. Its rules
are numbered, and only a person changes them.

**Format.** Background — layout, stack, verification commands — is prose. Every rule a
review can enforce sits under `## Rules`:

```
### C-3: Queries go through the module repository
- Rule: {one sentence a reviewer can check against a file and line}
- Why: {the reason, or the incident that taught it}
- Example: {a path in this repository that follows it}
- Severity: blocker / issue
- Status: active / retired ({date}: {reason})
```

- Numbers are never reused or renumbered. A retired rule keeps its heading and number.
- `blocker`: a violation shown with file and line makes a code review round `FAIL`
  (section 7), and a plan step that requires a violation is a critical plan issue.
  `issue`: a non-critical finding.
- Plans, reviews and checkpoints cite rules by number: "violates C-3 at
  `src/orders/refund.ts:34`".

**No rules yet.** When the file is missing or has no active rule, `sdd-plan`,
`sdd-review-plan`, `sdd-implement` and `sdd-review-code` say "No numbered project
conventions" once in their output and name `sdd-conventions`. That never blocks. A file
without numbered rules (written before this section) is read as guidance, and findings
against it are non-critical.

**Candidates.** A convention the code needs but the file does not state is a candidate,
never a rule. `sdd-review-code` records candidates in the `Convention Candidates` table of
`05`, and `sdd-implement` in its checkpoint, when:

- the same kind of finding comes back in a second round or a second place;
- the author had to choose between two patterns that both exist in the code, and the next
  task will face the same choice;
- a reviewer flags a pattern but can cite no rule for it.

A candidate has a number `K-{n}`, counted per task, a proposed rule sentence, evidence
(file:line) and a proposed severity. Candidates never block and never change the file.

**Changing the rules.** Only `sdd-conventions` changes the rules, on its own branch, and
only on the user's explicit decision for each one (section 8). Every decision on a
candidate goes to `.sdd/conventions-log.md`, so it is not proposed twice. A task branch
never changes the conventions file: a change must not rewrite the rules its own review
checks it against. If the candidate commit changes the file, reviews read the rules from
`base_branch` (`git show {base_branch}:.sdd/context/conventions.md`) and report the change
as a critical finding.
