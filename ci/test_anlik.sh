#!/bin/sh
# Gerçek bir Btrfs dosya sisteminde al / geri dön / sıfırla testi
set -eu
T=$(mktemp -d); A="python3 $PWD/packages/triloth-tools/usr/sbin/triloth-anlik"
truncate -s 300M $T/disk; mkfs.btrfs -q $T/disk; mkdir $T/ust; mount -o loop $T/disk $T/ust
trap 'umount $T/ust; rm -rf $T' EXIT
export TRILOTH_UST=$T/ust
btrfs -q subvolume create $T/ust/@
echo kurulum > $T/ust/@/dosya
$A fabrika
echo once > $T/ust/@/dosya
$A al test
AD=$($A liste | tail -n 1)
echo bozuk > $T/ust/@/dosya
echo EVET | $A geri-don "$AD"
grep -qx once $T/ust/@/dosya
echo EVET | $A sifirla
grep -qx kurulum $T/ust/@/dosya
if echo hayir | $A sifirla; then echo "onaysız sıfırladı"; exit 1; fi
# aynı saniyede art arda alınan görüntüler çakışmamalı
$A al hizli; $A al hizli
[ "$($A liste | grep -c hizli)" = 2 ]
[ ! -e $T/ust/@snapshots/*-hizli/@ ]
for i in 1 2 3 4 5 6 7 8 9 10 11; do $A al sinir >/dev/null; done
[ "$($A liste | wc -l)" = 10 ]
echo "BTRFS TESTİ GEÇTİ"
