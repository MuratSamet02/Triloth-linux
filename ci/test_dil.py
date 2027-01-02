#!/usr/bin/python3
"""LANGUAGE=ar ile: metin çevrilmeli, arayüz sağdan sola olmalı. xvfb-run ile."""
import os, subprocess, sys, tempfile
d = tempfile.mkdtemp()
for dil in ("en", "de", "ar", "ru", "zh_CN", "es", "fr"):
    os.makedirs("%s/%s/LC_MESSAGES" % (d, dil))
    subprocess.run(["msgfmt", "-c", "-o", "%s/%s/LC_MESSAGES/triloth.mo" % (d, dil), "po/%s.po" % dil], check=True)
os.environ.update(LANGUAGE="ar", LANG="C.UTF-8")
import gettext
asil = gettext.translation
gettext.translation = lambda alan, *a, **k: asil(alan, d, **k) if alan == "triloth" else asil(alan, *a, **k)
sys.path.insert(0, "packages/triloth-tools/usr/lib/triloth")
import ortak
from ortak import Gtk
w = Gtk.Window(title="Triloth Yedek")
b = Gtk.Button(label="Ayarla")
w.add(b)
w.show_all()
while Gtk.events_pending():
    Gtk.main_iteration()
assert b.get_label() != "Ayarla", "çeviri uygulanmadı"
assert b.get_direction() == Gtk.TextDirection.RTL
print("DİL TESTİ GEÇTİ")
