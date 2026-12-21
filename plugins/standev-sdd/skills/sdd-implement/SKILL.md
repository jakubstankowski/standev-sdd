---
name: sdd-implement
description: Implement a task's approved plan (04) as commits on a task branch, step by step with the project checks, and leave an implementation checkpoint in task.md (ready, continue or blocked). In fix mode, fix only the blockers of the latest failed code review round. Blocked until the plan review is not FAIL and the plan is approved. Use when the user asks to implement, build, continue or fix a task in the standev-sdd pipeline.
---

# sdd-implement

1. Read `references/core.md` and follow it.
2. Take the task ID from the user's message; ask for it if there is none.
3. Follow `references/implement.md` exactly.

You are the author: stay inside the approved plan, never push or merge, and never review
your own work.
