"""Windows'tan geçiş: arayüzden bağımsız işlevler."""
import hashlib, html, json, os, re, shutil
import xml.etree.ElementTree as ET

VERITABANI = os.environ.get("TRILOTH_ALT", "/usr/share/triloth/alternatifler.tsv")
KLASORLER = ("Documents", "Pictures", "Music", "Videos", "Desktop", "Downloads")

def alternatif(dosya):
    ad = os.path.basename(dosya).lower().rsplit(".", 1)[0]
    parcalar = set(re.findall(r"[a-z0-9]+", ad))
    bitisik = re.sub(r"[^a-z0-9]", "", ad)
    satirlar = [s.split("\t") for s in open(VERITABANI, encoding="utf-8").read().splitlines()]
    for anahtar, program, oneri in sorted(satirlar, key=lambda s: -len(s[0])):
        if anahtar in parcalar or (len(anahtar) >= 5 and anahtar in bitisik):
            return program, oneri
    return None

def yalitim_komutu(exe, onek, ortam):
    """Programa kişisel klasör yerine yalnızca kendi alanını gösterir."""
    ev = ortam["HOME"]
    cmd = ["bwrap", "--die-with-parent", "--ro-bind", "/usr", "/usr", "--ro-bind", "/etc", "/etc",
           "--symlink", "usr/bin", "/bin", "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
           "--proc", "/proc", "--dev", "/dev", "--dev-bind-try", "/dev/dri", "/dev/dri", "--ro-bind-try", "/sys", "/sys",
           "--tmpfs", "/tmp", "--ro-bind-try", "/tmp/.X11-unix", "/tmp/.X11-unix",
           "--ro-bind-try", "/var/lib", "/var/lib", "--bind", onek, ev]
    calisma = ortam.get("XDG_RUNTIME_DIR")
    if calisma:
        cmd += ["--tmpfs", calisma]
        for ad in (ortam.get("WAYLAND_DISPLAY"), "pulse", "pipewire-0"):
            if ad:
                cmd += ["--ro-bind-try", os.path.join(calisma, ad), os.path.join(calisma, ad)]
    if ortam.get("XAUTHORITY"):
        cmd += ["--ro-bind-try", ortam["XAUTHORITY"], ortam["XAUTHORITY"]]
    cmd += ["--ro-bind", exe, "/tmp/" + os.path.basename(exe), "--setenv", "WINEPREFIX", ev + "/wine"]
    hedef = "/tmp/" + os.path.basename(exe)
    return cmd + (["wine", "msiexec", "/i", hedef] if exe.lower().endswith(".msi") else ["wine", hedef])

def ozet(yol):
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for parca in iter(lambda: f.read(1 << 20), b""):
            h.update(parca)
    return h.hexdigest()

def dosya_listesi(kaynak):
    for klasor in KLASORLER:
        for kok, _, dosyalar in os.walk(os.path.join(kaynak, klasor)):
            for ad in dosyalar:
                yol = os.path.join(kok, ad)
                if os.path.isfile(yol) and not os.path.islink(yol):
                    yield os.path.relpath(yol, kaynak)

def kopyala(kaynak, hedef, ilerleme=lambda o: None, iptal=lambda: False):
    """Var olanın üzerine yazmaz; her kopyayı özetle doğrular. (kopyalanan, atlanan, hatalı) döner."""
    liste = list(dosya_listesi(kaynak))
    kopyalanan, atlanan, hatali = 0, [], []
    for i, goreli in enumerate(liste):
        if iptal():
            break
        a, b = os.path.join(kaynak, goreli), os.path.join(hedef, goreli)
        try:
            if os.path.exists(b):
                if ozet(a) != ozet(b):
                    atlanan.append(goreli)
            else:
                os.makedirs(os.path.dirname(b), exist_ok=True)
                shutil.copy2(a, b + ".triloth-parca")
                if ozet(a) != ozet(b + ".triloth-parca"):
                    os.remove(b + ".triloth-parca")
                    raise OSError("doğrulama uyuşmadı")
                os.replace(b + ".triloth-parca", b)
                kopyalanan += 1
        except OSError:
            hatali.append(goreli)
        ilerleme((i + 1) / len(liste))
    return kopyalanan, atlanan, hatali

def yer_imleri(kaynak, cikti):
    """Chrome ve Edge yer imlerini Firefox'un içe aktarabileceği HTML'e çevirir."""
    satirlar = []
    def gez(d):
        if d.get("type") == "url":
            satirlar.append('<DT><A HREF="%s">%s</A>' % (html.escape(d.get("url", "")), html.escape(d.get("name", ""))))
        elif d.get("children") is not None:
            satirlar.append("<DT><H3>%s</H3>\n<DL><p>" % html.escape(d.get("name", "")))
            for c in d["children"]:
                gez(c)
            satirlar.append("</DL><p>")
    for yol in ("AppData/Local/Google/Chrome/User Data/Default/Bookmarks",
                "AppData/Local/Microsoft/Edge/User Data/Default/Bookmarks"):
        tam = os.path.join(kaynak, yol)
        if os.path.isfile(tam):
            with open(tam, encoding="utf-8") as f:
                for kok in json.load(f).get("roots", {}).values():
                    if isinstance(kok, dict):
                        gez(kok)
    if not satirlar:
        return 0
    with open(cikti, "w", encoding="utf-8") as f:
        f.write("<!DOCTYPE NETSCAPE-Bookmark-file-1>\n<DL><p>\n%s\n</DL><p>\n" % "\n".join(satirlar))
    return sum(s.startswith("<DT><A") for s in satirlar)

def wifi_oku(yol):
    """'netsh wlan export profile key=clear' çıktısı. (ad, parola) ya da None."""
    ns = {"w": "http://www.microsoft.com/networking/WLAN/profile/v1"}
    metin = open(yol, "rb").read()
    if b"<!DOCTYPE" in metin:
        return None
    try:
        kok = ET.fromstring(metin)
    except ET.ParseError:
        return None
    ad = kok.findtext("w:SSIDConfig/w:SSID/w:name", namespaces=ns)
    parola = kok.findtext("w:MSM/w:security/w:sharedKey/w:keyMaterial", namespaces=ns)
    korumali = kok.findtext("w:MSM/w:security/w:sharedKey/w:protected", namespaces=ns)
    return (ad, parola) if ad and parola and korumali == "false" else None
