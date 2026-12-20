# Vytvorí feed/Packages, Packages.gz a index.json zo súborov .ipk
import gzip, hashlib, io, json, os, subprocess, sys, tarfile
FEED = sys.argv[1]
META = {
 "enigma2-plugin-extensions-pluginupdater": ("Aktualizácie pluginov", "Kontroluje a inštaluje nové verzie týchto pluginov."),
 "enigma2-plugin-extensions-pocasie": ("Počasie", "Animované počasie s predpoveďou, radarom a teplotou z Netatmo."),
 "enigma2-plugin-extensions-farskeoznamy": ("Farské oznamy", "Oznamy farnosti Chmeľnica na celú obrazovku."),
 "enigma2-plugin-extensions-obecchmelnica": ("Obec Chmeľnica", "Vývoz odpadu, úradná tabuľa a aktuality obce."),
 "enigma2-plugin-extensions-unifiprotect": ("UniFi Protect", "Kamery UniFi Protect a upozornenia na udalosti."),
 "enigma2-plugin-extensions-fusionsolar": ("Huawei FusionSolar", "Výroba a spotreba fotovoltiky."),
 "enigma2-plugin-extensions-filmdb": ("Filmová databáza", "Informácie o filmoch a seriáloch z TMDb."),
 "enigma2-plugin-extensions-streamquality": ("Kvalita streamu", "Bitrate a hodnotenie kvality programu."),
 "enigma2-plugin-extensions-homeycontrol": ("Homey ovládanie", "Ovládanie zariadení Homey."),
 "enigma2-hdg17-menuicons-dominik": ("Ikony menu hd_glass17", "Ikony vlastných pluginov do hlavného menu."),
}
CHANGES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "changes.json")
changes = json.load(open(CHANGES_FILE)) if os.path.isfile(CHANGES_FILE) else {}
blocks, index = [], {}
for fn in sorted(os.listdir(FEED)):
    if not fn.endswith(".ipk"):
        continue
    path = os.path.join(FEED, fn)
    data = open(path, "rb").read()
    out = subprocess.run(["ar", "p", path, "control.tar.gz"], capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(out)) as t:
        m = [x for x in t.getmembers() if x.name.endswith("control")][0]
        ctl = t.extractfile(m).read().decode()
    fields = dict(l.split(":", 1) for l in ctl.strip().split("\n") if ":" in l)
    fields = {k.strip(): v.strip() for k, v in fields.items()}
    pkg = fields["Package"]
    blk = ["Package: " + pkg, "Version: " + fields["Version"]]
    for k in ("Depends", "Recommends", "Section", "Architecture", "Maintainer"):
        if fields.get(k):
            blk.append("%s: %s" % (k, fields[k]))
    blk += ["MD5Sum: " + hashlib.md5(data).hexdigest(), "Size: %d" % len(data), "Filename: " + fn,
            "Description: " + fields.get("Description", pkg)]
    blocks.append("\n".join(blk))
    name, about = META.get(pkg, (pkg, ""))
    index[pkg] = {"name": name, "about": about, "version": fields["Version"], "changes": changes.get(pkg, {})}
txt = "\n\n".join(blocks) + "\n"
open(os.path.join(FEED, "Packages"), "w").write(txt)
with gzip.GzipFile(os.path.join(FEED, "Packages.gz"), "wb", mtime=0) as g:
    g.write(txt.encode())
json.dump(index, open(os.path.join(FEED, "index.json"), "w"), ensure_ascii=False, indent=1)
print(len(blocks), "balíkov")
