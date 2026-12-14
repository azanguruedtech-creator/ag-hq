#!/bin/bash
# Build the HQ site and publish it to https://hq.azanguru.com (password protected).
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tools/build_site.py
O=(-o ControlMaster=auto -o ControlPath=/tmp/agssh.sock -o ControlPersist=2h)
COPYFILE_DISABLE=1 tar --no-xattrs -czf /tmp/aghq-site.tgz -C site .
scp "${O[@]}" -q /tmp/aghq-site.tgz azanguru:/tmp/aghq-site.tgz
ssh "${O[@]}" azanguru 'set -e; D=/var/www/ag_hq/htdocs; N=$(mktemp -d); tar xzf /tmp/aghq-site.tgz -C $N; rm /tmp/aghq-site.tgz
sudo -n rsync -a --delete --exclude data/ $N/ $D/; rm -rf $N; sudo -n chown -R root:www-data $D; sudo -n find $D -type d -exec chmod 750 {} +; sudo -n find $D -type f -exec chmod 640 {} +; echo published'
rm /tmp/aghq-site.tgz
