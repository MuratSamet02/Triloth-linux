import os, subprocess, sys, time
TUR = @TUR@
def yaz(s):
    with open("/dev/ttyS0", "w") as f:
        f.write(s + "\n")
def pid(ad):
    r = subprocess.run(["pgrep", "-u", "triloth", "-n", "-x", ad], capture_output=True, text=True)
    return r.stdout.strip()
for _ in range(180):
    acilis = int(float(open("/proc/uptime").read().split()[0]))
    if pid("plasmashell"):
        break
    time.sleep(5)
else:
    yaz("TEST HATA plasma-acilmadi"); sys.exit()
yaz("TEST OLCUM acilis_sn %d" % acilis)
time.sleep(90)
env = dict(e.split("=", 1) for e in open("/proc/%s/environ" % pid("plasmashell")).read().split("\0") if "=" in e)
def kullanici(cmd):
    return subprocess.Popen(["runuser", "-u", "triloth", "--", "env"] + ["%s=%s" % i for i in env.items()] + cmd)
def sb():
    import glob
    f = glob.glob("/sys/firmware/efi/efivars/SecureBoot-*")
    return bool(f) and open(f[0], "rb").read()[-1] == 1
bozuk = subprocess.run(["systemctl", "--failed", "--no-legend", "--plain"], capture_output=True, text=True).stdout.split()
if bozuk:
    yaz("TEST HATA servis " + bozuk[0])
yaz("TEST BILGI secureboot=%d" % sb())
yaz("TEST BILGI " + " ".join(open("/proc/meminfo").read().split("\n")[2].split()))
durum = subprocess.run(["ufw", "status"], capture_output=True, text=True, env=dict(os.environ, LC_ALL="C")).stdout
if "Status: active" not in durum or "1714:1764" not in durum or "8765" in durum:
    yaz("TEST HATA guvenlik-duvari")
bellek = {s.split(":")[0]: int(s.split()[1]) for s in open("/proc/meminfo").read().splitlines()}
yaz("TEST OLCUM bosta_ram_mb %d" % ((bellek["MemTotal"] - bellek["MemAvailable"]) // 1024))
if "zram" not in open("/proc/swaps").read():
    yaz("TEST HATA zram-kapali")
k = kullanici(["sh", "-c", "test \"$(kreadconfig6 --file kscreenlockerrc --group Daemon --key Autolock)\" = false"])
if k.wait() != 0:
    yaz("TEST HATA canli-ekran-kilidi")
yaz("SAHNE masaustu"); time.sleep(8)
if TUR:
    subprocess.run(["pkill", "-f", "triloth-gorunum"])
    isler = [("gorunum-%d" % n, ["triloth-gorunum", str(n)]) for n in (0, 1, 2, 3)]
    isler += [("merkez-%d" % n, ["triloth-merkezi", str(n)]) for n in range(8)]
    isler += [("gizlilik", ["triloth-gizlilik"]), ("ayar", ["triloth-ayar"]), ("tasi", ["triloth-tasi"]), ("turkiye", ["triloth-turkiye"]), ("profil", ["triloth-profil"]), ("saglik", ["triloth-saglik"]), ("yz", ["triloth-yz"]),
              ("erisim", ["triloth-erisim"])]
    isler += [(n, ["triloth-" + n]) for n in ("yedek", "donus", "karne", "baglanti", "oyun", "aktar")]
    isler += [(c, [c]) for c in ("dolphin", "systemsettings", "plasma-discover")]
    for ad, cmd in isler:
        p = kullanici(cmd); time.sleep(20)
        yaz("TEST %s %s" % ("BILGI acildi" if p.poll() is None else "HATA kapandi", ad))
        yaz("SAHNE " + ad); time.sleep(8)
        log = "/home/triloth/.cache/triloth/hata.log"
        if os.path.exists(log):
            yaz("TEST HATA hata.log %s %s" % (ad, open(log).read().strip().split("\n")[-1][:200]))
            os.remove(log)
        subprocess.run(["pkill", "-u", "triloth", "-f", cmd[0]]); time.sleep(3)
yaz("TEST BITTI")
