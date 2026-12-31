#!/usr/bin/python3
# Yetkili yardımcı (sahte ufw ile) ve rapor temizleme testi
import os, subprocess, sys, tempfile
B = os.getcwd() + "/packages/triloth-tools/usr/"
T = tempfile.mkdtemp()
with open(T + "/ufw", "w") as f:
    f.write('#!/bin/sh\necho "$@" >> %s/kayit\n' % T)
os.chmod(T + "/ufw", 0o755)
env = dict(os.environ, PATH=T + ":" + os.environ["PATH"], TRILOTH_KOK=T)
run = lambda k, **kw: subprocess.run([sys.executable, B + "sbin/triloth-yetkili", k], env=env,
                                     capture_output=True, text=True, **kw)
oku = lambda: open(T + "/kayit").read().splitlines()
assert run("ilk").returncode == 0
assert "default deny incoming" in oku() and "--force enable" in oku()
assert not any("8765" in s for s in oku())
os.remove(T + "/kayit")
assert run("qr", input="").stdout.strip() == "ACIK"
acilan = [s for s in oku() if s.startswith("allow")]
assert acilan and ["delete " + s for s in acilan] == [s for s in oku() if s.startswith("delete")]
assert run("guncelleme-kapat").returncode == 0
assert 'Unattended-Upgrade "0"' in open(T + "/etc/apt/apt.conf.d/21triloth").read()
assert run("rm -rf /").returncode != 0
sys.path.insert(0, B + "lib/triloth")
from temizle import temizle
s = temizle("ali@x.com ali pc1 192.168.1.5 aa:bb:cc:dd:ee:ff fe80::1c2:3ff:fe4a:5 12:30:45", "ali", "pc1")
assert s == "<eposta> <kullanici> <makine> <ip> <mac> <ip6> 12:30:45", s
print("GÜVENLİK TESTİ GEÇTİ")
