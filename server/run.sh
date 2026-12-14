#!/bin/sh
# Root cron wrapper: runs the read-only collector as agprod and publishes its JSON.
#   no arg: full -> metrics.json (30 min) · --alert: full + email (09:00 IST) · --live: today only -> live.json (every minute)
set -eu
OUT=/var/www/ag_hq/htdocs/data
EXTRA="--skip-plugins"
NAME=metrics.json
[ "${1:-}" = "--alert" ] && EXTRA=""
[ "${1:-}" = "--live" ] && NAME=live.json
ARG=${1:-}; ARG=${ARG#--}
TMP=$(mktemp)
runuser -u agprod -- wp --path=/var/www/azanguru_com/htdocs --skip-themes $EXTRA eval-file /usr/local/lib/ag-hq/collect.php $ARG > "$TMP" 2>/dev/null
python3 -c "import json,sys;json.load(open(sys.argv[1]))" "$TMP"
install -o root -g www-data -m 640 "$TMP" "$OUT/$NAME"
rm -f "$TMP"
