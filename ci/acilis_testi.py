#!/usr/bin/python3
# bios | uefi | secureboot. Test kodu ISO'ya girmez; SMBIOS ile sanal makineye verilir.
import base64, os, shutil, subprocess, sys, time
mode = sys.argv[1]
os.makedirs("cikti/ekran", exist_ok=True)
log = "cikti/seri-%s.log" % mode
kod = open("ci/konuk_test.py").read().replace("@TUR@", str(mode == "bios"))
unit = ("[Unit]\nAfter=multi-user.target\n[Service]\nType=simple\nExecStart=/bin/sh -c 'echo %s | base64 -d | python3'\n"
        % base64.b64encode(kod.encode()).decode())
want = "[Unit]\nWants=triloth-test.service\n"
cred = lambda k, v: "type=11,value=io.systemd.credential.binary:%s=%s" % (k, base64.b64encode(v.encode()).decode())
cmd = ["qemu-system-x86_64", "-m", "4096", "-smp", "4", "-accel", "kvm", "-accel", "tcg", "-vga", "virtio",
       "-display", "none", "-cdrom", "cikti/triloth.iso", "-serial", "file:" + log, "-monitor", "stdio",
       "-smbios", cred("systemd.extra-unit.triloth-test.service", unit),
       "-smbios", cred("systemd.unit-dropin.multi-user.target", want)]
if mode != "bios":
    ms = ".ms" if mode == "secureboot" else ""
    sec = ".secboot" if mode == "secureboot" else ""
    shutil.copy("/usr/share/OVMF/OVMF_VARS_4M%s.fd" % ms, "/tmp/vars.fd")
    cmd += ["-machine", "q35,smm=on",
            "-drive", "if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M%s.fd" % sec,
            "-drive", "if=pflash,format=raw,file=/tmp/vars.fd"]
    if sec:
        cmd += ["-global", "driver=cfi.pflash01,property=secure,value=on"]
q = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, text=True)
def komut(k):
    q.stdin.write(k + "\n"); q.stdin.flush()
time.sleep(25); komut("sendkey ret")
seen, start, lines = 0, time.time(), []
while time.time() - start < 1500 and "TEST BITTI" not in lines:
    time.sleep(1)
    lines = [l.strip() for l in open(log, errors="ignore").read().split("\n")[:-1]] if os.path.exists(log) else []
    for l in lines[seen:]:
        if l.startswith(("TEST", "SAHNE")):
            print(mode, l, flush=True)
        if l.startswith("SAHNE"):
            komut("screendump cikti/ekran/%s-%s.png -f png" % (mode, l.split()[1]))
    seen = len(lines)
komut("screendump cikti/ekran/%s-son.png -f png" % mode); time.sleep(2); komut("quit"); q.wait(60)
hata = [l for l in lines if l.startswith("TEST HATA")]
# sınırlar yalnızca BIOS açılışında uygulanır; aşan değer yayını durdurur
if mode == "bios":
    import json
    sinir = json.load(open("ci/olcum-sinir.json"))
    olcum = {l.split()[2]: int(l.split()[3]) for l in lines if l.startswith("TEST OLCUM")}
    olcum["iso_mb"] = os.path.getsize("cikti/triloth.iso") // 1000000
    json.dump(olcum, open("cikti/olcum.json", "w"))
    for ad, ust in sinir.items():
        if ad not in olcum or olcum[ad] > ust:
            hata.append("sınır aşıldı: %s=%s (en çok %s)" % (ad, olcum.get(ad), ust))
if "TEST BITTI" not in lines:
    hata.append("test tamamlanmadı")
if mode == "secureboot" and "TEST BILGI secureboot=1" not in lines:
    hata.append("Secure Boot etkin değil")
sys.exit("\n".join(hata) if hata else 0)
