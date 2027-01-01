"""Sürücü önerisi ve geri alma planı (yan etkisiz)."""
def oneriler(lspci, nvidia_detect=""):
    """(paketler, uyarılar). lspci: 'lspci -nn' çıktısı."""
    paket, uyari = [], []
    satirlar = [s.lower() for s in lspci.splitlines()]
    ekran = [s for s in satirlar if "vga compatible" in s or "3d controller" in s]
    if any("[10de:" in s for s in ekran):
        kelimeler = nvidia_detect.split()
        if "nvidia-driver" in kelimeler:
            paket += ["linux-headers-amd64", "nvidia-driver", "firmware-misc-nonfree"]
        else:
            uyari.append("NVIDIA kartın güncel sürücüyle uyumlu görünmüyor; açık kaynak sürücüde bırakıldı.")
    ag = [s for s in satirlar if "network controller" in s or "ethernet controller" in s]
    if any("[14e4:" in s and "network controller" in s for s in ag):
        paket += ["firmware-brcm80211"]
    for kimlik, ad in (("[10ec:", "firmware-realtek"), ("[168c:", "firmware-atheros"), ("[8086:", "firmware-iwlwifi")):
        if any(kimlik in s for s in ag):
            paket.append(ad)
    return sorted(set(paket)), uyari

def geri_plani(once, sonra):
    """once/sonra: {paket: sürüm}. (silinecekler, eski sürümüne dönecekler)"""
    sil = sorted(p for p in sonra if p not in once)
    don = sorted("%s=%s" % (p, once[p]) for p in once if p in sonra and sonra[p] != once[p])
    return sil, don
