"""Ayar ve uygulama listesini tek dosyada taşır."""
import io, json, os, re, tarfile
AYARLAR = ["kdeglobals", "kwinrc", "kglobalshortcutsrc", "konsolerc", "dolphinrc", "kcminputrc",
           "plasma-org.kde.plasma.desktop-appletsrc", "triloth-yz.json"]
AD = re.compile(r"[A-Za-z0-9][A-Za-z0-9+._-]*")

def disa(hedef, ev, apt, flatpak):
    with tarfile.open(hedef, "w:gz") as t:
        veri = json.dumps({"apt": apt, "flatpak": flatpak}).encode()
        i = tarfile.TarInfo("uygulamalar.json")
        i.size = len(veri)
        t.addfile(i, io.BytesIO(veri))
        for a in AYARLAR:
            if os.path.isfile(ev + "/.config/" + a):
                t.add(ev + "/.config/" + a, "config/" + a)

def ice(kaynak, ev):
    """Yalnızca bilinen dosyaları yazar; paket adlarını süzer."""
    os.makedirs(ev + "/.config", exist_ok=True)
    with tarfile.open(kaynak) as t:
        u = json.load(t.extractfile("uygulamalar.json"))
        for m in t.getmembers():
            ad = m.name[len("config/"):]
            if m.isfile() and m.name.startswith("config/") and ad in AYARLAR:
                with open(ev + "/.config/" + ad, "wb") as f:
                    f.write(t.extractfile(m).read())
    return tuple([p for p in u[k] if AD.fullmatch(p)] for k in ("apt", "flatpak"))
