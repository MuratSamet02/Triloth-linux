"""Görünüm ayarlarını yedekleme, aktarma ve sıfırlama."""
import io, os, tarfile, time

DOSYALAR = ["plasma-org.kde.plasma.desktop-appletsrc", "plasmashellrc", "plasmarc", "kdeglobals", "kwinrc",
            "kglobalshortcutsrc", "kcminputrc", "kscreenlockerrc", "ksplashrc"]
SINIR = 2 * 1024 * 1024

def ev():
    return os.path.expanduser("~/.config")

def yedek_klasoru():
    d = os.path.expanduser("~/.local/share/triloth/yedekler")
    os.makedirs(d, exist_ok=True)
    return d

def disa_aktar(hedef):
    with tarfile.open(hedef, "w:gz") as t:
        for ad in DOSYALAR:
            yol = os.path.join(ev(), ad)
            if os.path.isfile(yol):
                t.add(yol, arcname=ad)

def yedekle():
    hedef = "%s/%s-%09d.tar.gz" % (yedek_klasoru(), time.strftime("%Y%m%d-%H%M%S"), time.time_ns() % 10**9)
    disa_aktar(hedef)
    return hedef

def son_yedek():
    d = yedek_klasoru()
    adlar = sorted(os.listdir(d))
    return os.path.join(d, adlar[-1]) if adlar else None

def oku(kaynak):
    """Yalnızca bilinen adlardaki normal dosyaları kabul eder."""
    veriler = {}
    with tarfile.open(kaynak, "r:gz") as t:
        for u in t:
            if u.name not in DOSYALAR or not u.isfile() or u.size > SINIR:
                raise ValueError("Bu dosya Triloth ayar yedeği değil: %s" % u.name)
            veriler[u.name] = t.extractfile(u).read()
    if not veriler:
        raise ValueError("Yedek boş.")
    return veriler

def yaz(veriler):
    """Listedeki dosyaları yedektekiyle aynı hale getirir."""
    os.makedirs(ev(), exist_ok=True)
    for ad in DOSYALAR:
        yol = os.path.join(ev(), ad)
        if os.path.lexists(yol):
            os.remove(yol)
        if ad in veriler:
            with open(yol, "wb") as f:
                f.write(veriler[ad])

def sifirla():
    yaz({})
    isaret = os.path.join(ev(), "triloth-kuruldu")
    if os.path.exists(isaret):
        os.remove(isaret)
