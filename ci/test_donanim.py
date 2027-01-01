#!/usr/bin/python3
import sys
sys.path.insert(0, "packages/triloth-tools/usr/lib/triloth")
from donanim import oneriler, geri_plani
nv = "01:00.0 VGA compatible controller [0300]: NVIDIA [10de:2484]"
assert "nvidia-driver" in oneriler(nv, "It is recommended to install the\n    nvidia-driver\npackage.")[0]
p, u = oneriler(nv, "nvidia-tesla-470-driver")
assert "nvidia-driver" not in p and u
assert oneriler("02:00.0 Network controller [0280]: Broadcom [14e4:43a0]")[0] == ["firmware-brcm80211"]
assert oneriler("00:02.0 VGA compatible controller [0300]: Intel [8086:0166]") == ([], [])
assert geri_plani({"a": "1", "k": "6.12"}, {"a": "1", "k": "6.16", "yeni": "1"}) == (["yeni"], ["k=6.12"])
print("DONANIM TESTİ GEÇTİ")
