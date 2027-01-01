"""Başlıklı düğme satırlarından pencere."""
import subprocess, gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

def terminal(komut):
    subprocess.Popen(["konsole", "-e", "sh", "-c", komut + '; echo; echo "Kapatmak için Enter"; read x'])

def bilgi(metin, soru=False):
    d = Gtk.MessageDialog(text=metin, buttons=Gtk.ButtonsType.YES_NO if soru else Gtk.ButtonsType.OK)
    c = d.run()
    d.destroy()
    return c == Gtk.ResponseType.YES

def goster(baslik, bolumler, not_=""):
    win = Gtk.Window(title=baslik)
    win.set_default_size(560, 400)
    win.set_position(Gtk.WindowPosition.CENTER)
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, margin=18)
    win.add(box)
    for ad, dugmeler in bolumler:
        box.pack_start(Gtk.Label(label=ad, xalign=0), False, False, 0)
        satir = Gtk.Box(spacing=8, homogeneous=True)
        for yazi, is_ in dugmeler:
            b = Gtk.Button(label=yazi)
            b.connect("clicked", lambda _, f=is_: f())
            satir.pack_start(b, True, True, 0)
        box.pack_start(satir, False, False, 0)
    if not_:
        box.pack_start(Gtk.Label(label=not_, wrap=True), False, False, 4)
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()
