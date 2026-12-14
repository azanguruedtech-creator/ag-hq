#!/bin/bash
# Publish the HQ site (https://hq.azanguru.com, login protected).
# Since 15 Dec 2026 GitHub is the single source: this pushes ag-hq, installs the
# trusted builder (build_site.py + site_assets) on the server, then rebuilds now.
# The server also pulls and rebuilds by itself every 10 minutes (server/sync.sh).
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tools/build_site.py >/dev/null   # local check that the build works
git push -q origin HEAD:main
O=(-o ControlMaster=auto -o ControlPath=/tmp/agssh.sock -o ControlPersist=2h)
COPYFILE_DISABLE=1 tar --no-xattrs -czf /tmp/aghq-builder.tgz -C tools build_site.py site_assets
scp "${O[@]}" -q /tmp/aghq-builder.tgz azanguru:/tmp/aghq-builder.tgz
ssh "${O[@]}" azanguru 'set -e; B=/usr/local/lib/ag-hq-builder; N=$(mktemp -d); tar xzf /tmp/aghq-builder.tgz -C $N; rm /tmp/aghq-builder.tgz
sudo -n rsync -a --delete $N/ $B/; rm -rf $N; sudo -n chown -R root:root $B; sudo -n chmod -R go-w,a+rX $B
sudo -n /usr/local/lib/ag-hq/sync.sh --force && echo published'
rm /tmp/aghq-builder.tgz
