---
name: sdd-done
description: Record the delivery manifest for a finished task, 06-implementation-done.md — specification coverage, files, planned units, tests, verification commands actually run, step-by-step UI test scenarios for a manual click-through, deviations and open items, without opinions. Use when the user says a task is finished and wants it closed in the standev-sdd pipeline.
---

# sdd-done

1. Read `references/core.md` and follow it.
2. Take the task ID from the user's message; ask for it if there is none.
3. Follow `references/done.md` exactly.

Stop if the code at `HEAD` is not the code the last review round judged.
A command you did not run is `Not run`, never `Passed`. Every manifest has UI test
scenarios; a scenario nobody clicked through is `Not run`.
