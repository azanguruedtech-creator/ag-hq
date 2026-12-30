#!/bin/sh
# Root cron wrapper: runs the read-only collector as agprod and publishes its JSON.
#   --usage: Quran+ and Quran Practice, paid and not paid -> usage.json (00:05 and three times a day)
#   --lessons: lesson drop-off counts -> lessons.json (daily)
#   no arg: full -> metrics.json (30 min) · --alert: full + email (09:00 IST) · --live: today only -> live.json (every minute)
set -eu
OUT=/var/www/ag_hq/htdocs/data
EXTRA="--skip-plugins"
NAME=metrics.json
SCRIPT=collect.php
[ "${1:-}" = "--alert" ] && EXTRA=""
[ "${1:-}" = "--live" ] && NAME=live.json
[ "${1:-}" = "--lessons" ] && { NAME=lessons.json; SCRIPT=lessons.php; }
THEMES="--skip-themes"
ARG=${1:-}; ARG=${ARG#--}
TMP=$(mktemp)
# Quran+ and Practice use: the plan of a learner comes from the theme, and older days are kept from the last file.
if [ "$ARG" = usage ]; then
  NAME=usage.json; SCRIPT=usage.php; EXTRA=""; THEMES=""
  AG_HQ_TEST_USERS=38181,114981; AG_HQ_USAGE_OLD=$(mktemp); export AG_HQ_TEST_USERS AG_HQ_USAGE_OLD
  [ -f "$OUT/$NAME" ] && cat "$OUT/$NAME" > "$AG_HQ_USAGE_OLD"; chmod 644 "$AG_HQ_USAGE_OLD"
fi
runuser -u agprod -- wp --path=/var/www/azanguru_com/htdocs $THEMES $EXTRA eval-file /usr/local/lib/ag-hq/$SCRIPT $ARG > "$TMP" 2>/dev/null
python3 -c "import json,sys;json.load(open(sys.argv[1]))" "$TMP"
install -o root -g www-data -m 640 "$TMP" "$OUT/$NAME"
rm -f "$TMP" "${AG_HQ_USAGE_OLD:-}"
