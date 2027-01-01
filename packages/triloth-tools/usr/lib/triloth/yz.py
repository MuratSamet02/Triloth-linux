import json, os

def yol():
    return os.path.expanduser("~/.config/triloth-yz.json")

def oku():
    """İkisi de varsayılan olarak kapalı."""
    try:
        with open(yol()) as f:
            d = json.load(f)
    except (OSError, ValueError):
        d = {}
    return {k: d.get(k) is True for k in ("yerel", "internet")}

def yaz(ayar):
    os.makedirs(os.path.dirname(yol()), exist_ok=True)
    with open(yol(), "w") as f:
        json.dump(ayar, f)

def az_bellek(meminfo="/proc/meminfo", sinir_kb=6 * 1024 * 1024):
    for s in open(meminfo):
        if s.startswith("MemTotal"):
            return int(s.split()[1]) < sinir_kb
    return True
