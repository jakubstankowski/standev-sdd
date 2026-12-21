# Run a task through the pipeline

Take one or more tasks from where they are to the next decision only a person can make,
without being asked stage by stage. You are the **controller**: you read the state, start
each stage, enforce the gates, count the loops and stop at the right moment. You never
make a decision of a person (core section 8), and you never merge or push.

## Inputs

- One or more task IDs, or "all open tasks": every folder in `tasks_dir` (not the archive)
  whose status is not `done`.
- `.sdd/config.yml`, especially `run` (budgets) and `checks`.

## How stages run

- **In a fresh context when you can.** Where the harness can start subagents or new
  sessions (a Task or Agent tool, Codex subagents), start every stage in its own, with a
  short brief: the skill name, the task ID, "follow the skill exactly", and "do not ask
  the user anything: return your questions and decisions to the controller". Review stages
  (`sdd-review-spec`, `sdd-review-plan`, `sdd-review-code`) must never run in the context
  that wrote the artifact they review; if no fresh context is available, say so once and
  run them in this session after re-reading only the artifacts, not the conversation.
- **Without subagents** (a chat, or a harness without them), run each stage yourself by
  following its reference file, one after another.
- **Questions go through you.** A stage under `sdd-run` does not ask the user. It returns
  its questions (clarifying questions, a split proposal, an approval) to you, and you
  decide whether they stop the run (below).
- **Loops need no permission to overwrite.** When the run sends an artifact back for
  correction (a spec after a failed spec review, a plan after a failed plan review), the
  author stage rewrites it without the usual question (core section 4) and follows the
  stale-artifact rules.
- **Check, do not trust.** After each stage, read `task.md` and the artifact it wrote
  before choosing the next step. A stage that reports success without the artifact, or
  with a result that does not match the file, is a failure: stop and report it.

## Next step for a task

Read `task.md` (or infer the status, core section 4) and act on the first matching row:

| State | Next step |
|---|---|
| No `00-raw-task.md` | With a tracker configured and a known ID, `sdd-fetch-tasks`; otherwise stop: **needs the ticket** |
| `fetched` | `sdd-spec`. If it returns clarifying questions, stop: **questions** |
| `specified` | `sdd-review-spec` (fresh context) |
| `spec_review: FAIL` | `sdd-spec` to correct the spec from `03`, then review again. Spec loop budget |
| `spec_reviewed` | `sdd-plan`. If it proposes a split, stop: **split** |
| `planned` | `sdd-review-plan` (fresh context), without its approval question |
| `plan_review: FAIL` | `sdd-plan` to correct the plan from `04-plan-review.md`, then review again. Plan loop budget |
| `plan_reviewed`, no `plan_approval` | Stop: **plan approval** |
| Checkpoint outcome `blocked` | Stop: **blocked**, with its Blocked on line. Once the user answers, `sdd-implement` with the answer |
| Checkpoint outcome `continue` | `sdd-implement` again (resume) |
| `plan_reviewed` and approved | `sdd-implement` |
| `implemented` | `sdd-review-code` (fresh context), without its approval question |
| `code_review: FAIL`, convergence round that recommends the plan | `sdd-plan` with that round as input, then the plan review and a new plan approval |
| `code_review: FAIL` | `sdd-implement` in fix mode, then a new review round. Code loop budget |
| Latest round not `FAIL`, no merge approval | Stop: **merge approval** |
| Merge approval recorded, no `06` | `sdd-done`, then stop: **ready to merge** |
| `done` | Stop: **ready to merge** if not merged yet; after the merge, the user runs `sdd-archive` |

For a split task, apply the table to each part in merge order: the next part starts only
when the previous one has its merge approval.

Run the rows one after another until a stop. Tell the user one line per stage as it ends
(stage, result, artifact).

## Budgets

The `run` keys in the config, with these defaults:

| Key | Default | Counts |
|---|---|---|
| `run.max_spec_rounds` | `2` | spec reviews in this run |
| `run.max_plan_rounds` | `2` | plan reviews in this run |
| `run.max_code_rounds` | `3` | code review rounds since the latest plan approval (from the Rounds table) |

When a loop reaches its budget without passing, stop: **budget**. Do not start another
round to see whether it would pass.

## When to stop

Stop the task and hand it to the user on:

- **questions** — blocking clarifying questions from `sdd-spec`;
- **split** — `sdd-plan` proposes splitting the task into parts;
- **plan approval** — the plan passed its review (core section 8);
- **merge approval** — a code review round passed (core section 8);
- **ready to merge** — the manifest is written; merging is the user's;
- **budget** — a loop used up its budget;
- **blocked** — `sdd-implement` stopped as blocked, a stage hit a recorded decision or an
  invariant it cannot keep, or a gate failed in a way the table does not cover;
- the user interrupts.

At a stop, ask the question the stop needs and wait. Record a decision only as core
section 8 says. After a yes to an approval, continue the run from the table.

## Several tasks

Order the tasks by `depends_on`: a task waits until every task it depends on is `done`.
A stop on one task does not stop the others: continue with every task that does not depend
on it, then report all stops together.

## Report to the user

At every stop, fit it on one screen:

- Per task: ID, where it is (status, review results, rounds used), and the stop
- For each stop, the one question or action it needs, with the facts to decide (review
  summary, open issues, risk, the commit for a merge approval)
- What ran in this session: stages, results, commits
- Convention candidates the run collected, and whether the project has no numbered
  conventions yet: never a stop, never decided by the run; name `sdd-conventions`
- What the run will do after the answer
