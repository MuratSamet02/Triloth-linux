"""Sağlık denetimleri: (ad, puan, denetim, onarım komutu)."""
import os, shutil, subprocess

def kos(*a):
    try:
        r = subprocess.run(a, capture_output=True, text=True, timeout=30, env=dict(os.environ, LC_ALL="C"))
        return r.returncode, r.stdout
    except (OSError, subprocess.TimeoutExpired):
        return 1, ""

DENETIMLER = [
    ("İnternet", 20, lambda: kos("nm-online", "-q", "-t", "5")[0] == 0, "sudo systemctl restart NetworkManager"),
    ("Disk alanı", 15, lambda: shutil.disk_usage("/").free > 3 * 10**9, "sudo apt-get clean; flatpak uninstall --unused"),
    ("Paketler", 20, lambda: kos("dpkg", "--audit") == (0, ""), "sudo dpkg --configure -a && sudo apt-get -f install"),
    ("Servisler", 15, lambda: kos("systemctl", "--failed", "--no-legend") == (0, ""), "sudo systemctl reset-failed; systemctl --failed"),
    ("Ses", 10, lambda: kos("pactl", "info")[0] == 0, "systemctl --user restart pipewire pipewire-pulse wireplumber"),
    ("Güvenlik duvarı", 20, lambda: kos("systemctl", "is-active", "ufw")[0] == 0, "sudo ufw --force enable"),
]

def denetle(denetimler=DENETIMLER):
    """(puan 0-100, [(ad, iyi mi, onarım)])"""
    satirlar, alinan, toplam = [], 0, 0
    for ad, puan, sinama, onarim in denetimler:
        try:
            iyi = bool(sinama())
        except Exception:
            iyi = False
        satirlar.append((ad, iyi, onarim))
        toplam += puan
        alinan += puan if iyi else 0
    return round(100 * alinan / toplam), satirlar
