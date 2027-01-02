"""restic komutları: disk/NAS klasörü, sftp: ya da rclone: deposu."""
import json, os, shlex

def yol(ad):
    return os.path.expanduser("~/.config/triloth-yedek" + ad)

def ayarla(depo, sifre):
    os.makedirs(os.path.dirname(yol("")), exist_ok=True)
    with open(yol(".json"), "w") as f:
        json.dump({"depo": depo}, f)
    with os.fdopen(os.open(yol(".sifre"), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f:
        f.write(sifre + "\n")

def ortam():
    with open(yol(".json")) as f:
        depo = json.load(f)["depo"]
    return {"RESTIC_REPOSITORY": depo, "RESTIC_PASSWORD_FILE": yol(".sifre")}

def komut(is_, dosya=""):
    ev = os.path.expanduser("~")
    k = {"al": "(restic cat config >/dev/null 2>&1 || restic init) && restic backup %s --exclude %s"
               % (shlex.quote(ev), shlex.quote(ev + "/.cache")),
         "dogrula": "restic check --read-data-subset=5%",
         "liste": "restic snapshots",
         "yukle": "restic restore latest --target %s --include %s"
                  % (shlex.quote(ev + "/Geri-yuklenen"), shlex.quote(dosya))}[is_]
    return " ".join("export %s=%s;" % (a, shlex.quote(b)) for a, b in ortam().items()) + " " + k
