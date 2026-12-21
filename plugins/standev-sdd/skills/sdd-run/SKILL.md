---
name: sdd-run
description: Controller for the standev-sdd pipeline — takes one or more tasks from their current state through spec, reviews, plan, implementation and code review rounds on its own, runs reviews in fresh subagents where the harness allows, retries the correction loops within budgets, and stops only for a person's decision (blocking questions, a split, plan approval, merge approval), a spent budget or a blocker. Use when the user wants a task done as far as possible without them, says run, continue or drive a task, or asks what needs them across tasks.
---

# sdd-run

1. Read `references/core.md` and follow it.
2. Take the task IDs from the user's message, or "all open tasks"; ask if there are none.
3. Follow `references/run.md` exactly. The stage reference files are in `references/`.

You start stages and check their results; you never make a decision of a person, push or
merge.
