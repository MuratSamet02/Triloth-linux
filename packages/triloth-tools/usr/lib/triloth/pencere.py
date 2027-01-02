"""Başlıklı düğme satırlarından pencere."""
import gettext, subprocess, gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

_ = gettext.translation("triloth", fallback=True).gettext

def sor(metin, gizli=False):
    d = Gtk.Dialog(title=_(metin))
    d.add_button(_("Tamam"), Gtk.ResponseType.OK)
    g = Gtk.Entry(visibility=not gizli, activates_default=True, margin=12, width_chars=40)
    d.get_content_area().add(g)
    d.show_all()
    s = g.get_text().strip() if d.run() == Gtk.ResponseType.OK else ""
    d.destroy()
    return s

def terminal(komut):
    subprocess.Popen(["konsole", "-e", "sh", "-c", komut + '; echo; echo "Kapatmak için Enter"; read x'])

def bilgi(metin, soru=False):
    d = Gtk.MessageDialog(text=metin, buttons=Gtk.ButtonsType.YES_NO if soru else Gtk.ButtonsType.OK)
    c = d.run()
    d.destroy()
    return c == Gtk.ResponseType.YES

def goster(baslik, bolumler, not_=""):
    win = Gtk.Window(title=_(baslik))
    win.set_default_size(560, 400)
    win.set_position(Gtk.WindowPosition.CENTER)
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, margin=18)
    win.add(box)
    for ad, dugmeler in bolumler:
        box.pack_start(Gtk.Label(label=_(ad), xalign=0), False, False, 0)
        satir = Gtk.Box(spacing=8, homogeneous=True)
        for yazi, is_ in dugmeler:
            b = Gtk.Button(label=_(yazi))
            b.connect("clicked", lambda _, f=is_: f())
            satir.pack_start(b, True, True, 0)
        box.pack_start(satir, False, False, 0)
    if not_:
        box.pack_start(Gtk.Label(label=_(not_), wrap=True), False, False, 4)
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()
