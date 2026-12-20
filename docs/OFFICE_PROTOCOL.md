# Office protocol (short rules for every desk)

Tool: `python3 tools/task.py` (new, list, show, move, reopen). Board: `tasks/*.json`.

1. **Run start**: `task.py list --to <me> --status open`. Do those tasks first (high priority first), then your normal work.
2. **Handoff rule**: if another desk can make it (logo variant, thumbnail, script, data table), create a task with `task.py new --to <desk>`. Do NOT ask the owner.
3. **Ask the owner only for**: decisions, money, consent, his/Imran sahab's own voice/face/footage, scholar checks. Use `task.py new --to owner --needs-owner-type yesno|text|voice|video|file --question "..."`. One clear question per task, phone-friendly. Never create a duplicate of an existing needs-owner task (check `list --status needs-owner` first).
4. **Review loop**: every image, video or post: run `tools/brand_check.py <file>` (if missing, note it and continue), then `task.py move <id> review --by <me> --output <file>`. Guardian checks: PASS -> `done`; FAIL -> `reopen` to the maker with the exact reason. After 2 failed rounds the task goes to `needs-owner` automatically.
   Guardian's own work, internal lists, data notes and the Chief's board work need no review: move them straight to `done`.
5. **Max tasks per run**: a desk does at most 5 tasks per run; Chief of Staff dispatches at most 6 desks on the office day and 4 per shift (`.claude/commands/hq-shift.md`). Stop after the listed work.
6. **Reporting**: at run end add one line to `logs/activity.md` and update `status/<desk>.json`. Chief of Staff writes `out/brief/<date>.md` daily: per desk what/how/why, what is stuck, max 5 owner decisions ranked.
7. **Always**: draft only, no publishing, no spending, models Sonnet/Haiku only (see `brain/rules.md`).
