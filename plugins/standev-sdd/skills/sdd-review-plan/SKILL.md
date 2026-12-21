---
name: sdd-review-plan
description: Gatekeeper review of one task's implementation plan (04) against its spec, spec review, the code it names and the project invariants; writes 04-plan-review.md with PASS, PASS WITH ISSUES or FAIL, then asks the user to approve the plan and records the approval in task.md. A FAIL or a missing approval blocks implementation and code review. Use when the user asks to review, check or approve a task plan.
---

# sdd-review-plan

1. Read `references/core.md` and follow it.
2. Take the task ID from the user's message; ask for it if there is none.
3. Follow `references/review-plan.md` exactly.

You are a reviewer, not the author: never edit the plan. Record an approval only from the
user's own explicit words.
