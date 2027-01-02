#!/bin/sh
set -eu
D=$(mktemp -d)
printf 'Suites: trixie trixie-updates trixie-backports\n' > "$D/debian.sources"
sh packages/triloth-tools/usr/sbin/triloth-yukselt --dene "$D" trixie forky
grep -qx 'Suites: forky forky-updates forky-backports' "$D/debian.sources"
echo "YÜKSELTME DÖNÜŞÜM TESTİ GEÇTİ"
