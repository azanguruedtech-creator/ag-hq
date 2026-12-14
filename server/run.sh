#!/bin/sh
# Root cron wrapper: runs the read-only collector as agprod and publishes its JSON.
set -eu
OUT=/var/www/ag_hq/htdocs/data
EXTRA="--skip-plugins"
[ "${1:-}" = "--alert" ] && EXTRA=""
TMP=$(mktemp)
runuser -u agprod -- wp --path=/var/www/azanguru_com/htdocs --skip-themes $EXTRA eval-file /usr/local/lib/ag-hq/collect.php ${1:-} > "$TMP" 2>/dev/null
python3 -c "import json,sys;json.load(open(sys.argv[1]))" "$TMP"
install -o root -g www-data -m 640 "$TMP" "$OUT/metrics.json"
rm -f "$TMP"
