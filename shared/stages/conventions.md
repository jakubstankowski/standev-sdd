# Project conventions — numbered rules and candidates

Keep `.sdd/context/conventions.md` true to how the project writes code (core section 14):
draft its numbered rules, turn the convention candidates that task reviews left behind
into rules the user accepts, and retire rules the user drops. You prepare every change;
the user decides each one.

## Choose the mode

- **Create** — the file is missing, or it has no `## Rules` section with a `C-` rule:
  draft rules from the code and from the existing prose.
- **Collect** — the default once rules exist: gather open candidates and propose them.
- **Retire** — the user names a rule to drop, or to replace with a new wording.

Say which mode before reading anything else.

## Branch

Rules change on their own branch, never inside a task.

- On `base_branch`: create `sdd/conventions-{YYYY-MM-DD}` from it and switch to it.
- On a task branch (one that matches `branch_pattern`, or one with a task's unmerged
  code): stop. A task must not change the rules its own review checks it against; ask the
  user to switch to `base_branch` first.
- On any other branch: say which one and ask before using it.
- Uncommitted changes that are not yours stop the stage. Never stash, reset or discard
  them. Never push or merge.

In chat mode, ask the user to paste `conventions.md`, `conventions-log.md` and the
candidates, and return both files as fenced blocks.

## Create

1. Read what the project says about its code: `AGENTS.md`, `CLAUDE.md`, the existing
   `conventions.md` if it has prose, linter and formatter configs, `CONTRIBUTING.md`, and
   three to five representative modules per layer (backend, frontend, tests).
2. Draft a rule only for a pattern the code follows consistently. Each rule cites at least
   one path in this repository as its example. A pattern followed only in some places is
   not a rule: list it as an open question instead.
3. What a linter or formatter already enforces is not a rule; name the command under
   Verification.
4. Keep existing prose as background above `## Rules`. Turn each checkable statement in it
   ("queries go through the repository", "no inline copy") into a rule without changing
   its meaning. A statement marked `TODO: confirm` stays out of the rules.
5. Propose `Severity: blocker` only where a violation breaks something: module
   boundaries, data access, security, money, anything an invariant leans on. Everything
   else is `issue`.

## Collect

1. Find the candidates: the `## Convention Candidates` table of every
   `05-code-review*.md`, and the `Convention candidates` line of the implementation
   checkpoint in each `task.md`, in `tasks_dir` and `archive_dir`. Read them as they are on
   the current branch; candidates that live only on unmerged task branches are not seen
   yet — say so if `sdd-run` or the user mentioned such tasks.
2. Leave out every candidate already in `.sdd/conventions-log.md` (matched by task ID and
   `K-` number).
3. Group candidates that say the same thing. A pattern found in two or more tasks is
   stronger evidence; say in how many.
4. Compare each group with the active rules. Already covered by `C-n`: propose a new
   wording of `C-n` or rejection as a duplicate. Contradicts `C-n`: say so; the user picks.
5. Open the evidence in the current code. A candidate whose evidence no longer exists is
   proposed for rejection, with the reason.

## Retire

Never delete a rule. Mark it `Status: retired ({date}: {reason})` and keep its heading and
number. A new wording is a new rule with the next number; the old one is retired with
"replaced by C-n".

## Ask

Present everything in one message, numbered, so the user can answer in one line ("accept
1 and 3, reject 2, 4 as issue"):

- the proposed rule sentence, its severity and why
- the evidence (file:line) and the tasks it came from
- your recommendation — accept, reject, or merge into `C-n` — with one sentence of reason

Apply only the user's explicit decisions (core section 8). An item the user does not
decide stays open: do not log it, it comes back next time. Never accept a rule on your own,
and never under `sdd-run`.

## Output

- `.sdd/context/conventions.md` — accepted rules appended under `## Rules` with the next
  free number, in the format of core section 14; retired rules marked; new wordings
  applied.
- `.sdd/conventions-log.md` — created from this structure if missing, one row per decision:

```
# Conventions log

Every decision on a convention rule or candidate. `sdd-conventions` reads it so that a
candidate is never proposed twice.

| Date | Candidate | Decision | Rule | Who |
|---|---|---|---|---|
```

  - Candidate: `{TASK-ID} K-{n}`, or `—` for a rule drafted in create mode or a retirement.
  - Decision: `accepted`, `merged`, `rejected`, `created` or `retired`.
  - Rule: the `C-` number it became or changed, or `—` for a rejection.
  - Who: as core section 8.
- One commit with both files: subject `Update project conventions`, a body listing the
  rule numbers added, changed and retired, and the trailer your harness requires.

## Report to the user

- Rules added, changed and retired, by number
- Candidates rejected, and candidates still open
- The branch and the commit
- Next: open a pull request from the branch. Reviews use the new rules once it is merged
  into `base_branch`; rounds already reviewed are not re-judged.
