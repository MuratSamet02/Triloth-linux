#!/usr/bin/python3
"""Gerçek restic ile yedek, doğrulama ve tek dosya geri yükleme."""
import os, subprocess, sys, tempfile
os.environ["HOME"] = ev = tempfile.mkdtemp()
sys.path.insert(0, "packages/triloth-tools/usr/lib/triloth")
import yedek
open(ev + "/belge.txt", "w").write("triloth")
yedek.ayarla(tempfile.mkdtemp() + "/depo", "deneme parola")
for k in (yedek.komut("al"), yedek.komut("dogrula"), yedek.komut("yukle", ev + "/belge.txt")):
    subprocess.run(["sh", "-c", k], check=True)
assert open(ev + "/Geri-yuklenen" + ev + "/belge.txt").read() == "triloth"
os.environ.update(RCLONE_CONFIG_BULUT_TYPE="local")
yedek.ayarla("rclone:bulut:" + tempfile.mkdtemp() + "/depo", "deneme parola")
for k in (yedek.komut("al"), yedek.komut("dogrula")):
    subprocess.run(["sh", "-c", k], check=True)
print("YEDEK TESTİ GEÇTİ")
