#!/usr/bin/python3
import os, sys, tempfile
sys.path.insert(0, "packages/triloth-tools/usr/lib/triloth")
T = tempfile.mkdtemp(); os.environ["HOME"] = T
from arama import bul
from saglik import denetle
import yz
p = {"Cihazlar": [("Yazıcı", 1), ("Sürücü kurucu", 2)], "Güvenlik": [("Şifre kasası", 3)]}
assert [x[1] for x in bul(p, "SURUCU")] == ["Sürücü kurucu"] and [x[1] for x in bul(p, "yazici")] == ["Yazıcı"]
assert [x[1] for x in bul(p, "güvenlik şifre")] == ["Şifre kasası"] and bul(p, "yokboyle") == []
def patla(): raise OSError
puan, s = denetle([("a", 30, lambda: True, "x"), ("b", 10, lambda: False, "y"), ("c", 10, patla, "z")])
assert puan == 60 and [o for _, iyi, o in s if not iyi] == ["y", "z"]
assert yz.oku() == {"yerel": False, "internet": False}
open(T + "/m", "w").write("MemTotal: 4000000 kB\n"); assert yz.az_bellek(T + "/m")
yz.yaz({"yerel": "evet", "internet": True}); assert yz.oku() == {"yerel": False, "internet": True}
print("AŞAMA 8 TESTİ GEÇTİ")
