#!/bin/sh
# Bağımlılıkları depodan doğrular ve sürümlerini yazar; biri yoksa hata verir
set -eu
sed -i 's/^Components: main$/Components: main contrib non-free non-free-firmware/' /etc/apt/sources.list.d/debian.sources
apt-get update
EKSIK=0; : > paket-surumleri.txt
for p in $(sed -n 's/^Depends: //p' packages/*/DEBIAN/control | tr ',' '\n' | tr -d ' '); do
  case $p in triloth-*) continue;; esac
  v=$(apt-cache policy "$p" | sed -n 's/^ *Candidate: //p')
  if [ -z "$v" ] || [ "$v" = "(none)" ]; then echo "EKSİK PAKET: $p"; EKSIK=1; else echo "$p $v" >> paket-surumleri.txt; fi
done
exit $EKSIK
