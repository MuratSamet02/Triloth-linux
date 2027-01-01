#!/usr/bin/python3
import json, os, sys, tempfile
B = os.getcwd() + "/packages/triloth-tools/usr/"
os.environ["TRILOTH_ALT"] = B + "share/triloth/alternatifler.tsv"
sys.path.insert(0, B + "lib/triloth")
import windows as w
assert w.alternatif("PhotoshopSetup.exe")[0] == "Photoshop"
assert w.alternatif("winrar-x64-701tr.exe")[0] == "WinRAR"
assert w.alternatif("qbittorrent_setup.exe")[0] == "qBittorrent"
assert w.alternatif("passwordtool.exe") is None and w.alternatif("bilinmeyen.msi") is None
c = w.yalitim_komutu("/home/a/x.msi", "/home/a/onek", {"HOME": "/home/a"})
assert c[c.index("--bind") + 1:c.index("--bind") + 3] == ["/home/a/onek", "/home/a"]
assert c.count("--bind") == 1 and c[-4:] == ["wine", "msiexec", "/i", "/tmp/x.msi"]
T = tempfile.mkdtemp(); K, H = T + "/k", T + "/h"
os.makedirs(K + "/Documents"); os.makedirs(H + "/Documents")
for ad, s in [("a", "1"), ("b", "2")]:
    open(K + "/Documents/" + ad, "w").write(s)
open(H + "/Documents/b", "w").write("farkli")
assert w.kopyala(K, H) == (1, ["Documents/b"], []) and open(H + "/Documents/b").read() == "farkli"
assert w.kopyala(K, T + "/h2", iptal=lambda: True)[0] == 0
p = K + "/AppData/Local/Google/Chrome/User Data/Default"; os.makedirs(p)
json.dump({"roots": {"bar": {"name": "x", "children": [{"type": "url", "name": "<a>", "url": "https://a.tr"}]}}}, open(p + "/Bookmarks", "w"))
assert w.yer_imleri(K, T + "/y.html") == 1 and "&lt;a&gt;" in open(T + "/y.html").read()
x = '<WLANProfile xmlns="http://www.microsoft.com/networking/WLAN/profile/v1"><SSIDConfig><SSID><name>Ev</name></SSID></SSIDConfig><MSM><security><sharedKey><protected>%s</protected><keyMaterial>12345678</keyMaterial></sharedKey></security></MSM></WLANProfile>'
open(T + "/w.xml", "w").write(x % "false"); assert w.wifi_oku(T + "/w.xml") == ("Ev", "12345678")
open(T + "/w.xml", "w").write(x % "true"); assert w.wifi_oku(T + "/w.xml") is None
print("WINDOWS TESTİ GEÇTİ")
