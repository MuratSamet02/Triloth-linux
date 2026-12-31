import ipaddress, re

def _ip6(m):
    try:
        ipaddress.IPv6Address(m.group(0))
    except ValueError:
        return m.group(0)
    return "<ip6>"

def temizle(metin, kullanici, makine):
    """Rapordan kimlik bilgilerini çıkarır."""
    metin = re.sub(r"\b([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}\b", "<mac>", metin)
    metin = re.sub(r"\b(\d{1,3}\.){3}\d{1,3}\b", "<ip>", metin)
    metin = re.sub(r"(?<![\w:])[0-9a-fA-F]{0,4}(?::[0-9a-fA-F]{0,4}){2,7}(?![\w:])", _ip6, metin)
    metin = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "<eposta>", metin)
    for ad, yerine in ((kullanici, "<kullanici>"), (makine, "<makine>")):
        if ad:
            metin = re.sub(r"\b%s\b" % re.escape(ad), yerine, metin)
    return metin
