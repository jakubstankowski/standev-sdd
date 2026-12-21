---
name: sdd-update
description: Update a repository set up with an older standev-sdd to the version of the installed skills — compares sdd_version in .sdd/config.yml, lists the new config keys, what changes for tasks in progress and for the conventions, and after a yes adds the keys and sets sdd_version. Says how to update the skills when the repository is newer than them. Use when the user wants to update, upgrade or migrate standev-sdd in a repository.
---

# sdd-update

1. Read `references/core.md` and follow it.
2. Follow `references/update.md` exactly.

Never change a task folder, never lower `sdd_version`, and never write the config without
the user's yes.
