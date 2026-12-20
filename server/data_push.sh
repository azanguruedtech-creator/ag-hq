#!/bin/bash
# AG HQ: push business totals and the founder's phone answers/tasks to the private
# GitHub repo ag-hq-data, so the cloud AI office can read them. Cron, hourly at :10 IST
# (server clock is IST), just before the :15 IST office runs. Only the server writes ag-hq-data.
# What goes: data/{metrics,live,ads}.json (totals only, no learner personal data) and
# inbox/{answers,tasks}/*.json (text). Uploaded media stays on the server.
# Off switch: remove /etc/ag-hq/sync.enabled
set -euo pipefail
exec 9>/run/ag-hq-push.lock; flock -n 9 || exit 0
[ -f /etc/ag-hq/sync.enabled ] || exit 0
G=/var/lib/ag-hq-git; R=$G/ag-hq-data; D=/var/www/ag_hq/htdocs/data; I=/var/lib/ag-hq/inbox
run() { sudo -u aghqgit -H "$@"; }
cd /tmp
if [ ! -d "$R/.git" ]; then
  run git -c core.symlinks=false clone -q gh-aghqdata:azanguruedtech-creator/ag-hq-data.git "$R"
  run git -C "$R" config core.symlinks false
fi
run git -C "$R" pull -q --ff-only origin main
install -d -o aghqgit -g aghqgit "$R/data" "$R/inbox/answers" "$R/inbox/tasks"
for f in metrics live ads lessons; do
  [ -f "$D/$f.json" ] && install -o aghqgit -g aghqgit -m 644 "$D/$f.json" "$R/data/$f.json"
done
for k in answers tasks; do
  rsync -a --delete --include='*.json' --exclude='*' "$I/$k/" "$R/inbox/$k/"
  chown -R aghqgit:aghqgit "$R/inbox/$k"; find "$R/inbox/$k" -type f -exec chmod 644 {} +
done
run git -C "$R" add -A
if ! run git -C "$R" diff --cached --quiet; then
  run git -C "$R" -c user.name="AG HQ server" -c user.email="ag-hq-server@users.noreply.github.com" \
    commit -qm "Server data $(date -u +%Y-%m-%dT%H:%MZ)"
  run git -C "$R" push -q origin main
  logger -t ag-hq-push "pushed"
fi
