# Ortak hata penceresi ve arka plan işi
import gettext, os, sys, threading, traceback, gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib, GObject

def hata_goster(mesaj, ayrinti=""):
    d = Gtk.MessageDialog(text=mesaj, buttons=Gtk.ButtonsType.OK)
    d.format_secondary_text(ayrinti[:300])
    d.run()
    d.destroy()

def _kanca(tip, deger, iz):
    klasor = os.path.expanduser("~/.cache/triloth")
    os.makedirs(klasor, exist_ok=True)
    with open(klasor + "/hata.log", "a") as f:
        f.write("".join(traceback.format_exception(tip, deger, iz)))
    hata_goster("Bir şeyler ters gitti. Ayrıntı hata raporuna kaydedildi.", str(deger))

sys.excepthook = _kanca

_ = gettext.translation("triloth", fallback=True).gettext
_DIL = (os.environ.get("LANGUAGE") or os.environ.get("LC_ALL") or os.environ.get("LC_MESSAGES") or os.environ.get("LANG") or "")[:2]
if _DIL in ("ar", "fa", "he"):
    Gtk.Widget.set_default_direction(Gtk.TextDirection.RTL)

def _cevir(w, *a):
    ciftler = []
    if isinstance(w, Gtk.Button):
        ciftler.append((w.get_label, w.set_label))
    elif isinstance(w, Gtk.Label) and not w.get_use_markup():
        ciftler.append((w.get_label, w.set_label))
    elif isinstance(w, Gtk.Window):
        ciftler.append((w.get_title, w.set_title))
    if isinstance(w, Gtk.Entry):
        ciftler.append((w.get_placeholder_text, w.set_placeholder_text))
    for al, koy in ciftler:
        m = al()
        if m and _(m) != m:
            koy(_(m))
    return True

for _t in (Gtk.Window, Gtk.Button, Gtk.Label, Gtk.Entry):
    GObject.type_class_ref(_t)
GObject.add_emission_hook(Gtk.Widget, "map", _cevir)

def arka(is_, bitti=None):
    """is_ ayrı iş parçacığında çalışır; bitti(sonuç) arayüzde çağrılır."""
    def calis():
        try:
            sonuc = is_()
        except Exception as e:
            GLib.idle_add(hata_goster, "İşlem tamamlanamadı.", str(e))
            return
        if bitti:
            GLib.idle_add(lambda: bitti(sonuc) and False)
    threading.Thread(target=calis, daemon=True).start()
