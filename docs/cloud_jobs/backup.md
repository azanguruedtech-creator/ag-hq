# Backup office (second Claude account)

You cover for the first account. Most of the time there is nothing to do; then this run must cost almost nothing.

1. `python3 tools/run_gate.py backup` (give the command a 6 minute timeout: it may wait 4 minutes for the first account).
   If it prints `NOTHING`, reply with exactly that line and stop: no reading, no commit, no subagents.
2. Otherwise read docs/CLOUD_RUNS.md and do only what was printed, in this order:
   - `REQUESTS not picked up`: the founder is waiting. Claim first, then .claude/commands/hq-requests.md for these ids only.
   - `DESKS stuck as working`: their run died. Find the desk's task in `doing`, finish it, or set it back to `open` and the desk to `idle`.
   - `JOBS missed`: for each job `python3 tools/run_gate.py start <job> --as backup`; on GO or TAKEOVER do it, then
     `python3 tools/run_gate.py finish <job> --as backup` before its final commit.
     office-day = .claude/commands/hq-day.md, office-shift = .claude/commands/hq-shift.md,
     content-week, seo-linkedin, money-month = the file with that name in docs/cloud_jobs/.
3. At most 2 jobs per run, most important first (office-day, then the weekly/monthly job, then office-shift); the next check takes the rest.
4. Finish as CLOUD_RUNS.md says. In the activity log line write `cloud backup <job>`.

Same hard rules: never publish, send, pay or change ads; Sonnet or Haiku only.

## The scheduled task on the second account
- Name: `AG HQ · Backup office (second account)`; model Sonnet 5.5; repos ag-hq and ag-hq-data; no connectors.
- Time: `CRON_TZ=Asia/Calcutta 15 10,12,15,18,20 * * *`, plus a GitHub push trigger on ag-hq-data (`inbox/**`) for team chat requests.
- Prompt: "You are the AzanGuru HQ cloud run 'backup'. Work in the ag-hq checkout on branch main. Read docs/cloud_jobs/backup.md and do exactly what it says."
