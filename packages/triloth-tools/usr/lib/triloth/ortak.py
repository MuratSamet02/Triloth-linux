# Ortak hata penceresi ve arka plan işi
import os, sys, threading, traceback, gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib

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
