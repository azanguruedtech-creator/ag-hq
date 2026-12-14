#!/bin/bash
# AG HQ: pull the AI office's work from GitHub (ag-hq) and rebuild https://hq.azanguru.com.
# Runs from cron as root every 10 minutes. Safety:
#  - git runs as the unprivileged user aghqgit (read-only deploy key for ag-hq);
#  - only DATA is taken from GitHub (out/, status/, tasks/, logs/, approvals/, brain/);
#    the builder code always runs from the trusted copy in /usr/local/lib/ag-hq-builder,
#    never code pulled from GitHub; symlinks in the repo stop the build;
#  - the live data/ folder (collector output) is never touched.
# Off switch: remove /etc/ag-hq/sync.enabled
set -euo pipefail
exec 9>/run/ag-hq-sync.lock; flock -n 9 || exit 0
[ -f /etc/ag-hq/sync.enabled ] || exit 0
G=/var/lib/ag-hq-git; R=$G/ag-hq; B=/usr/local/lib/ag-hq-builder; D=/var/www/ag_hq/htdocs
run() { sudo -u aghqgit -H "$@"; }
cd /tmp
if [ ! -d "$R/.git" ]; then
  run git -c core.symlinks=false clone -q gh-aghq:azanguruedtech-creator/ag-hq.git "$R"
  run git -C "$R" config core.symlinks false
fi
run git -C "$R" pull -q --ff-only origin main
if [ -n "$(find "$R" -path "$R/.git" -prune -o -type l -print -quit)" ]; then
  logger -t ag-hq-sync "refused: symlink in repo"; exit 1
fi
STAMP="$(run git -C "$R" rev-parse HEAD):$(cat "$B/build_site.py" "$B"/site_assets/* | sha256sum | cut -c1-16)"
[ "$STAMP" = "$(cat "$G/.built" 2>/dev/null || true)" ] && [ "${1:-}" != "--force" ] && exit 0
OUT=$(mktemp -d); chown aghqgit "$OUT"; trap 'rm -rf "$OUT"' EXIT
run env AGHQ_ROOT="$R" AGHQ_SITE="$OUT/site" timeout 120 python3 -I "$B/build_site.py" >/dev/null
[ -s "$OUT/site/index.html" ] || { logger -t ag-hq-sync "build produced no index"; exit 1; }
rsync -a --delete --exclude data/ "$OUT/site/" "$D/"
chown -R root:www-data "$D"; find "$D" -type d -exec chmod 750 {} +; find "$D" -type f -exec chmod 640 {} +
echo "$STAMP" > "$G/.built"
logger -t ag-hq-sync "built ${STAMP%%:*}"
