# Update a repository to this version of standev-sdd

Two things can be out of date: the skills installed for an agent, and the files in the
repository that older skills wrote. This stage brings the repository up to the version of
these rules (core section 2, Versions) and tells the user how to update the skills.
Repository mode only; in chat mode, explain that an update needs a repository and stop.

## What changed, per version

| Version | What changes for a repository set up with an earlier version |
|---|---|
| 0.3 | Plan review and plan approval before implementation (`sdd-review-plan`). Code review rounds on one commit, with checks and a merge approval per commit. `sdd-implement` and `sdd-run`. Numbered conventions and `sdd-conventions`. New config keys: `sdd_version`, `checks`, `branch_pattern`, `run`. |

Every version from the repository's `sdd_version` (exclusive) up to these rules applies.
A repository without `sdd_version` was set up with 0.2 or earlier.

## Step 1 — Compare versions

Read `sdd_version` from `.sdd/config.yml` and compare it with these rules, MAJOR.MINOR as
numbers (0.10 is higher than 0.9).

- No `.sdd/config.yml`: nothing to update. Propose `sdd-init`.
- Higher than these rules: the installed skills are older than the repository. Change
  nothing. Tell the user to update the skills with the same command they installed them
  with (the "Install" section of the standev-sdd README): `npx skills add
  jakubstankowski/standev-sdd` again, their agent's plugin manager, or a new `sdd.skill`
  upload in chat apps.
- Equal: the repository is up to date. Say so and stop.
- Missing or lower: continue.

## Step 2 — Prepare the change, read-only

Read the config, the conventions file and every `task.md` in `tasks_dir` (not the
archive). Then show the user, in one message:

1. **Config keys to add** — each key of core section 2 that the config lacks, with a
   proposed value: `checks` from the lint, test and build commands in the manifests, CI
   workflows or `AGENTS.md`; `branch_pattern` and `run` with their defaults. Never propose
   a change to a key that already has a value.
2. **`sdd_version`** — set to the version of these rules.
3. **Conventions** — a conventions file without numbered rules stays valid as guidance
   (core section 14). Propose `sdd-conventions` to number it, as a separate step on its
   own branch; never number it here.
4. **Tasks in progress** — one line per task whose next stage will behave differently.
   Task folders are not changed; they stay valid:
   - `planned` (or the old `scaffolded`) without `plan_review`: next is `sdd-review-plan`,
     then the plan approval.
   - a later status without `plan_review`: the next stage asks once whether to continue
     without a reviewed plan (core section 8).
   - a `05` without a `Rounds` table: the next review round treats it as round 1.
   - `code_reviewed` without `candidate`: `sdd-done` cannot match the code to a review;
     the task needs a new review round first.
5. **Everyone on the team** — every person and agent working in this repository must
   update their skills before running a stage on a task. Skills from 0.2 do not read
   `sdd_version`: an old `sdd-review-code` overwrites review rounds and merge approvals.

Then ask whether to apply items 1 and 2.

## Step 3 — Write after a yes

Only on the user's explicit yes:

- Add the accepted keys to `.sdd/config.yml` with the comments the template
  (`assets/config.yml`) gives them. Keep every existing line, comment and order as it is.
- Set `sdd_version`. Never lower it.
- Do not commit unless the user asks; propose the subject `Update standev-sdd config to
  {version}`.

## Report to the user

- The keys written and the new `sdd_version`
- The tasks in progress and the next step of each
- That everyone must update their skills before running a stage
- Next: `sdd-conventions` if the conventions have no numbered rules, otherwise the next
  stage of a task in progress
