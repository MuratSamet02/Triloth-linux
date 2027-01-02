#!/usr/bin/python3
"""Boş diske kur -> diskten aç -> güncelle -> geri dön -> yeniden aç.
Calamares arayüzü ve GRUB test edilmez: çekirdek doğrudan QEMU'ya verilir."""
import base64, glob, os, subprocess, sys, time
ISO, DISK = "cikti/triloth.iso", "/tmp/kurulum.qcow2"

KUR = r"""
set -eux
mkfs.btrfs -f /dev/vda
mount /dev/vda /mnt
btrfs subvolume create /mnt/@
btrfs subvolume create /mnt/@home
umount /mnt
mount -o subvol=@ /dev/vda /mnt
unsquashfs -f -d /mnt /run/live/medium/live/filesystem.squashfs
printf '/dev/vda / btrfs subvol=@ 0 0\n/dev/vda /home btrfs subvol=@home 0 0\n' > /mnt/etc/fstab
sync
umount /mnt
"""
GUNCELLE = r"""
set -eux
test "$(findmnt -no FSTYPE /)" = btrfs
/usr/sbin/triloth-anlik al elle
/usr/sbin/triloth-anlik liste | tail -n 1 > /home/onceki
mkdir -p /tmp/p/DEBIAN /tmp/p/etc
printf 'Package: triloth-deneme\nVersion: 1\nArchitecture: all\nMaintainer: t <t@t>\nDescription: t\n' > /tmp/p/DEBIAN/control
echo yeni > /tmp/p/etc/triloth-deneme
dpkg-deb -b /tmp/p /tmp/p.deb
apt-get install -y /tmp/p.deb
test -f /etc/triloth-deneme
echo EVET | /usr/sbin/triloth-anlik geri-don "$(cat /home/onceki)"
sync
"""
DOGRULA = r"""
set -eux
test ! -e /etc/triloth-deneme
if dpkg -s triloth-deneme; then exit 1; fi
test -f /home/onceki
"""

def calistir(ad, betik, args):
    log = "cikti/kurulum-%s.log" % ad
    # seri konsoldaki getty açık dosyayı koparır (vhangup): durdur, çıktıyı sonda yaz
    ic = ("#!/bin/bash\nsystemctl mask --runtime --now serial-getty@ttyS0.service\n"
          "if bash -c \"$(echo %s | base64 -d)\" >/tmp/adim.log 2>&1; then S=TAMAM; else S=HATA; fi\n"
          "cat /tmp/adim.log >/dev/ttyS0\necho SONUC $S >/dev/ttyS0\nsystemctl poweroff\n"
          % base64.b64encode(betik.encode()).decode())
    unit = ("[Unit]\nAfter=multi-user.target\n[Service]\nType=simple\nExecStart=/bin/bash -c 'echo %s | base64 -d | bash'\n"
            % base64.b64encode(ic.encode()).decode())
    cred = lambda k, v: "type=11,value=io.systemd.credential.binary:%s=%s" % (k, base64.b64encode(v.encode()).decode())
    cmd = ["qemu-system-x86_64", "-m", "4096", "-smp", "4", "-accel", "kvm", "-accel", "tcg", "-display", "none",
           "-serial", "file:" + log, "-drive", "file=%s,if=virtio" % DISK,
           "-smbios", cred("systemd.extra-unit.triloth-kur.service", unit),
           "-smbios", cred("systemd.unit-dropin.multi-user.target", "[Unit]\nWants=triloth-kur.service\n")] + args
    subprocess.run(cmd, timeout=3600, check=True)
    cikti = open(log, errors="ignore").read()
    if "SONUC TAMAM" not in cikti:
        print("\n".join(cikti.splitlines()[-80:]), flush=True)
        sys.exit("Kurulum testi başarısız: " + ad)
    print("TAMAM", ad, flush=True)

subprocess.run(["qemu-img", "create", "-f", "qcow2", DISK, "40G"], check=True)
subprocess.run(["xorriso", "-osirrox", "on", "-indev", ISO, "-extract", "/live", "/tmp/live"], check=True)
cekirdek, initrd = sorted(glob.glob("/tmp/live/vmlinuz*"))[-1], sorted(glob.glob("/tmp/live/initrd*"))[-1]
ortak = ["-kernel", cekirdek, "-initrd", initrd, "-append"]
calistir("kur", KUR, ["-cdrom", ISO] + ortak + ["boot=live components console=ttyS0"])
diskten = ortak + ["root=/dev/vda rootflags=subvol=@ rw console=ttyS0"]
calistir("guncelle", GUNCELLE, diskten)
calistir("dogrula", DOGRULA, diskten)
