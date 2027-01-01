def sade(s):
    """Türkçe harf farklarını yok sayar."""
    return s.replace("İ", "i").replace("I", "ı").lower().translate(str.maketrans("çğıöşüâ", "cgiosua"))

def bul(sayfalar, metin):
    parcalar = sade(metin).split()
    return [(baslik, ad, is_) for baslik, ogeler in sayfalar.items() for ad, is_ in ogeler
            if all(p in sade(baslik + " " + ad) for p in parcalar)]
