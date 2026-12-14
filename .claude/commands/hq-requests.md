---
description: Process owner tasks and answers since last run
---
Run `python3 tools/task.py list --status open` and check tasks with from=owner or needs-owner tasks the owner answered (history/answers) since the last run in logs/activity.md. If there are none, say "Kuch naya nahi" and exit immediately. Otherwise dispatch only those tasks to their desks (max 6, Sonnet/Haiku), send results to guardian via review, log, and give a short Hinglish summary.
