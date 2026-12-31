#!/usr/bin/python3
import io, os, sys, tarfile, tempfile
T = tempfile.mkdtemp()
os.environ["HOME"] = T
sys.path.insert(0, "packages/triloth-tools/usr/lib/triloth")
import ayarlar
os.makedirs(T + "/.config")
yaz = lambda ad, s: open(T + "/.config/" + ad, "w").write(s)
oku = lambda ad: open(T + "/.config/" + ad).read()
yaz("kdeglobals", "ilk"); yaz("triloth-kuruldu", ""); yaz("baska", "dokunma")
ayarlar.disa_aktar(T + "/y.tar.gz")
yaz("kdeglobals", "degisti"); yaz("kwinrc", "yeni")
ayarlar.yaz(ayarlar.oku(T + "/y.tar.gz"))
assert oku("kdeglobals") == "ilk" and not os.path.exists(T + "/.config/kwinrc")
a = ayarlar.yedekle(); b = ayarlar.yedekle()
assert a != b and ayarlar.son_yedek() == b
ayarlar.sifirla()
assert not os.path.exists(T + "/.config/kdeglobals") and not os.path.exists(T + "/.config/triloth-kuruldu")
assert oku("baska") == "dokunma"
for ad, tur in [("../kacak", tarfile.REGTYPE), ("/etc/passwd", tarfile.REGTYPE), ("kdeglobals", tarfile.SYMTYPE)]:
    with tarfile.open(T + "/kotu.tar.gz", "w:gz") as t:
        u = tarfile.TarInfo(ad); u.type = tur; u.linkname = "/etc/passwd"; t.addfile(u, io.BytesIO(b""))
    try:
        ayarlar.oku(T + "/kotu.tar.gz")
    except ValueError:
        continue
    raise SystemExit("kötü yedek kabul edildi: " + ad)
print("AYAR TESTİ GEÇTİ")
