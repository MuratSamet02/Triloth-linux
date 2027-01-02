#!/bin/sh
# Kullanım: ./build.sh SÜRÜM   (debian:trixie içinde, root)
set -eu
V=$1; ARCH=${ARCH:-amd64}; KOK=$(pwd); O=$KOK/cikti; rm -rf "$O" /root/pkg /root/iso; mkdir -p "$O/apt" /root/pkg /root/iso
for p in packages/*; do
  n=$(basename "$p"); cp -a "$p" "/root/pkg/$n"
  sed -i "s/@VERSION@/$V/" "/root/pkg/$n/DEBIAN/control"
  # web'den yüklenen dosyalar çalıştırma iznini kaybeder; burada geri ver
  for f in "/root/pkg/$n"/DEBIAN/p* "/root/pkg/$n"/usr/local/bin/* "/root/pkg/$n"/usr/sbin/* "/root/pkg/$n"/etc/grub.d/*; do
    [ ! -f "$f" ] || chmod 755 "$f"
  done
  for po in "$KOK"/po/*.po; do
    [ "$n" = triloth-tools ] || break
    l=$(basename "$po" .po); mkdir -p "/root/pkg/$n/usr/share/locale/$l/LC_MESSAGES"
    msgfmt -c -o "/root/pkg/$n/usr/share/locale/$l/LC_MESSAGES/triloth.mo" "$po"
  done
  if [ "$ARCH" = arm64 ]; then
    sed -i 's/grub-efi-amd64-signed/grub-efi-arm64-signed/; s/ wine,//' "/root/pkg/$n/DEBIAN/control"
  fi
  dpkg-deb --root-owner-group --build "/root/pkg/$n" "$O/apt/${n}_${V}_all.deb"
done
cd /root/iso
lb config --distribution trixie --architectures "$ARCH" --debian-installer none --backports true \
  --archive-areas "main contrib non-free non-free-firmware" --uefi-secure-boot enable \
  --iso-volume TRILOTH --iso-application Triloth --iso-publisher Triloth \
  --bootappend-live "boot=live components quiet splash locales=tr_TR.UTF-8 keyboard-layouts=tr timezone=Europe/Istanbul username=triloth hostname=triloth user-fullname=Triloth"
I=config/includes.chroot
mkdir -p config/packages.chroot config/package-lists config/hooks/normal $I/usr/lib/firefox-esr/distribution $I/etc/flatpak/remotes.d
cp "$O"/apt/*.deb config/packages.chroot/
echo "triloth-desktop calamares calamares-settings-debian" > config/package-lists/triloth.list.chroot
cp "$KOK"/live/hooks/* config/hooks/normal/
[ "$ARCH" = amd64 ] || rm config/hooks/normal/9400-wine32.hook.chroot
chmod 755 config/hooks/normal/*.hook.*
cp "$KOK"/live/policies.json $I/usr/lib/firefox-esr/distribution/
mkdir -p $I/usr/lib/thunderbird/distribution $I/usr/share/triloth
cp "$KOK"/live/thunderbird-policies.json $I/usr/lib/thunderbird/distribution/policies.json
echo "${GITHUB_REPOSITORY:-}" > $I/usr/share/triloth/depo
wget -O $I/etc/flatpak/remotes.d/flathub.flatpakrepo https://dl.flathub.org/repo/flathub.flatpakrepo
if [ -n "${APT_GPG_KEY:-}" ]; then
  echo "$APT_GPG_KEY" | gpg --batch --import
  mkdir -p $I/usr/share/keyrings $I/etc/apt/sources.list.d
  gpg --batch --export > $I/usr/share/keyrings/triloth.gpg
  ( cd "$O/apt" && apt-ftparchive packages . > Packages && gzip -kf Packages
    apt-ftparchive -o APT::FTPArchive::Release::Origin=Triloth release . > ../Release && mv ../Release .
    gpg --batch --yes --clearsign -o InRelease Release && gpg --batch --yes -abs -o Release.gpg Release )
  printf 'Types: deb\nURIs: %s\nSuites: ./\nSigned-By: /usr/share/keyrings/triloth.gpg\n' "$APT_URL" > $I/etc/apt/sources.list.d/triloth.sources
  gpg --batch --export > "$O/apt/triloth.gpg"
fi
# lb hata verirse betik de hata versin (tee çıkış kodunu yutmasın)
rm -f /root/lb-hata
{ lb build 2>&1 || touch /root/lb-hata; } | tee "$O/derleme.log" | tail -n 120
[ ! -e /root/lb-hata ] || { grep -n -B3 "^E:" "$O/derleme.log" | tail -n 40; exit 1; }
ls ./*.iso
cp ./*.iso "$O/triloth.iso"
