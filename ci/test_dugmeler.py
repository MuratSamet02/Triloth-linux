#!/usr/bin/python3
"""Her pencerenin her düğmesine basar (komutlar taklit edilir). xvfb-run ile çalıştır."""
import glob, io, os, runpy, subprocess, sys, tempfile
os.environ["HOME"] = tempfile.mkdtemp()
kok = os.path.abspath("packages/triloth-tools/usr")
sys.path.insert(0, kok + "/lib/triloth")
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk
import ortak, aktar, yedek

class Sahte:
    returncode, stdout_metni = 0, ""
    def __init__(self, *a, **k):
        self.stdin, self.stdout, self.stderr = io.StringIO(), io.StringIO("ACIK\n"), ""
    def poll(self): return 0
    def wait(self, *a): return 0
    def terminate(self): pass
subprocess.Popen = Sahte
subprocess.run = lambda *a, **k: subprocess.CompletedProcess(a, 0, "", "")
Gtk.Dialog.run = lambda self: Gtk.ResponseType.CANCEL
hatalar, basilan = [], []
sys.excepthook = lambda t, v, i: hatalar.append("%s: %r" % (ad, v))

def dugmeler(w):
    if isinstance(w, Gtk.Button) and not isinstance(w, (Gtk.CheckButton, Gtk.FileChooserButton)):
        yield w
    elif isinstance(w, Gtk.Container):
        for c in w.get_children():
            yield from dugmeler(c)

def ana():
    for w in Gtk.Window.list_toplevels():
        for b in list(dugmeler(w)):
            if w.get_visible():
                b.clicked()
                basilan.append(ad)
        w.destroy()
Gtk.main, Gtk.main_quit = ana, lambda *a: None

for ad in "merkezi gizlilik yedek donus karne baglanti oyun aktar yz saglik".split():
    sys.argv = [kok + "/local/bin/triloth-" + ad]
    try:
        runpy.run_path(sys.argv[0], run_name="__main__")
    except Exception as e:
        hatalar.append("%s: %r" % (ad, e))
    sys.excepthook = lambda t, v, i: hatalar.append("%s: %r" % (ad, v))

# gizlilik karnesi: sahte flatpak ile doğru override komutları verilmeli
komutlar = []
def flatpak(a, **k):
    komutlar.append(list(a))
    m = "org.x.Y" if "list" in a else "[Context]\nshared=network;ipc;\n" if "info" in a else ""
    return subprocess.CompletedProcess(a, 0, m, "")
subprocess.run, ad = flatpak, "karne"
runpy.run_path(kok + "/local/bin/triloth-karne", run_name="__main__")
for s in ("--unshare=network", "--nodevice=all", "--nosocket=pulseaudio", "--reset"):
    assert ["flatpak", "override", "--user", s, "org.x.Y"] in komutlar, s

# aktarım gidiş-dönüş
a, b = tempfile.mkdtemp(), tempfile.mkdtemp()
os.makedirs(a + "/.config")
open(a + "/.config/kwinrc", "w").write("x")
aktar.disa(a + "/t.tgz", a, ["vim", "a;rm -rf /"], ["org.x.Y"])
assert aktar.ice(a + "/t.tgz", b) == (["vim"], ["org.x.Y"]) and open(b + "/.config/kwinrc").read() == "x"
print("%d düğmeye basıldı" % len(basilan))
sys.exit("\n".join(hatalar) if hatalar else 0)
