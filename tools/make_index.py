# Vytvorí feed/Packages, Packages.gz a index.json zo súborov .ipk
import gzip, hashlib, io, json, os, subprocess, sys, tarfile
FEED = sys.argv[1]
META = {
 "enigma2-plugin-extensions-pluginupdater": ("Moje pluginy pre VU", "obchod s pluginmi a aktualizácie",
   "Obchod s mojimi pluginmi: inštalácia nových pluginov, aktualizácie jedným OK a odinštalovanie. Nové verzie a pluginy ponúkne sám počas sledovania TV."),
 "enigma2-plugin-extensions-pocasie": ("Počasie", "animované počasie, predpoveď a radar",
   "Moderné počasie s kreslenou animovanou krajinou (dážď, sneh, búrky), predpoveďou na hodiny a dni, zrážkovým radarom, kvalitou ovzdušia a teplotou z vonkajšieho senzora Netatmo."),
 "enigma2-plugin-extensions-farskeoznamy": ("Farské oznamy", "oznamy farnosti Chmeľnica",
   "Týždenné farské oznamy, čítania a úmysly svätých omší farnosti Chmeľnica na celú obrazovku. Zväčšenie, posúvanie a upozornenie na nové oznamy počas TV."),
 "enigma2-plugin-extensions-obecchmelnica": ("Obec Chmeľnica", "vývoz odpadu, úradná tabuľa, aktuality",
   "Kalendár vývozu odpadu s pripomienkou večer predtým, úradná tabuľa s PDF prílohami na celú obrazovku, aktuality obce a úradné hodiny obecného úradu."),
 "enigma2-plugin-extensions-unifiprotect": ("UniFi Protect", "kamery a udalosti UniFi Protect",
   "Živý obraz a snímky z kamier UniFi Protect, mriežka kamier, zoznam udalostí a vyskakovacie okno pri pohybe alebo zvonení počas TV."),
 "enigma2-plugin-extensions-fusionsolar": ("Huawei FusionSolar", "výroba a spotreba fotovoltiky",
   "Prehľad fotovoltiky Huawei FusionSolar: aktuálna výroba, spotreba, batéria a denné štatistiky."),
 "enigma2-plugin-extensions-filmdb": ("Filmová databáza", "filmy a seriály z TMDb",
   "Informácie o filme alebo seriáli, ktorý práve beží: hodnotenie, obsah, herci a podobné tituly z databázy TMDb, na celú obrazovku."),
 "enigma2-plugin-extensions-streamquality": ("Kvalita streamu", "bitrate a hodnotenie kvality programu",
   "Ukazuje dátový tok (bitrate) obrazu a zvuku a hodnotí kvalitu programu. Voliteľný malý odznak v rohu obrazovky."),
 "enigma2-plugin-extensions-homeycontrol": ("Homey ovládanie", "ovládanie zariadení Homey",
   "Ovládanie svetiel a zariadení cez Homey priamo z prijímača."),
 "enigma2-hdg17-menuicons-dominik": ("Ikony menu hd_glass17", "ikony pre celé menu, bez otáznikov",
   "Farebné ikony pre celé menu skinu hd_glass17 – hlavné menu aj všetky podmenu (asi 140 položiek, 41 druhov ikon). Položkám z pluginov po štarte doplní vhodnú ikonu podľa názvu, takže sa už nikde neukáže otáznik."),
}
META["enigma2-plugin-extensions-mojdom"] = ("Môj dom", "ovládanie domu cez Homey – len pre Dominika",
   "Aplikácia určená pre používateľa Dominik. Ovládanie domu cez Homey Pro: prehľad domu, miestnosti so svetlami, "
   "žalúziami a zásuvkami, tok energie z fotovoltiky a batérie s grafom, kúrenie Viessmann, bezpečnosť (zámok s PIN, "
   "ventily, okná, hlásiče) a upozornenia počas TV (dopratá práčka, otvorené okno pri kúrení, poplach). Poštová schránka svieti nad TV obrazom, kým poštu nevyberieš.")
META["enigma2-plugin-extensions-techmagazin"] = ("Tech magazín", "novinky: satelit, smarthome, mobily, technológie",
   "Domáce aj zahraničné novinky zo sveta satelitov, smarthome, mobilov a technológií – zahraničné preložené do slovenčiny. Rubrika „Týka sa ťa“ podľa tvojich zariadení, ranný prehľad a dôležité správy počas TV, QR kód na článok v mobile.")
META["enigma2-plugin-extensions-vudoktor"] = ("VU+ Doktor", "zdravie prijímača, diagnostika a opravy",
   "Stará sa o prijímač: skóre zdravia, procesor, pamäť, teplota a flash s grafmi, 12 diagnostických testov (pády Enigma2 a ich príčina, únik pamäte, čas, sieť, tunery, OScam, balíky, EPG, záloha), bezpečné automatické opravy, nočná údržba, voliteľný AI asistent a záložka Prijímače v dome s tokom signálu z paraboly cez multiswitch do izieb.")
META["enigma2-plugin-extensions-menuanim"] = ("Animácia v menu", "VU+ Solo 4K poháňa OpenATV – len pre Dominika",
   "Aplikácia určená pre používateľa Dominik (skin hd_glass17). V prázdnom mieste vľavo v menu (hlavné aj podmenu) animácia: skutočný VU+ Solo 4K posiela svetelné impulzy do jadra OpenATV 8 a z neho do Enigma2, Pythonu, OScamu a pluginov. Dole model, verzia a ako dlho prijímač beží.")
META["enigma2-plugin-extensions-kinoepg"] = ("KinoEPG", "moderný TV program s plagátmi",
   "Prehľadný TV program namiesto pôvodného EPG (dá sa vrátiť v nastaveniach): mriežka staníc s tvojimi piconami, veľký detail vybranej relácie, galéria Dnes večer s plagátmi a filtrami Filmy / Seriály / Šport / Dokumenty / Deti. OK prepne na bežiacu reláciu alebo ponúkne pripomenutie či nahrávanie, červené nahráva. Plagáty z vlastného priečinka, PosterX alebo TMDB (kľúč z FilmDB), hodnotenie vždy so zdrojom. Funguje aj bez internetu a bez disku.")
META["enigma2-plugin-extensions-radia"] = ("Rádiá", "slovenské, české rádiá a nemecké šlágre",
   "Internetové rádiá v modernom vzhľade: kompletný zoznam slovenských a českých staníc a nemecké šlágre (zdroj radio-browser.info, aktualizuje sa sám). Logá staníc, práve hraná skladba a história, obľúbené s vlastným poradím a rýchlou voľbou číslom, hľadanie, celá obrazovka s vizualizérom (video pri staniciach, ktoré ho vysielajú), hranie na pozadí s lištou počas TV, časovač vypnutia a budík s rádiom. Nastavenia cez MENU.")
META["enigma2-bootlogo-dominik"] = ("Bootlogo", "Je určená pre Dominik Soós",
   "Je určená pre Dominik Soós.")
META["enigma2-bootlogo-ultimo"] = ("Bootlogo Ultimo 4K", "Obec Chmeľnica – pre VU+ Ultimo 4K",
   "Obrázok Obec Chmeľnica s VU+ Ultimo 4K a OpenATV pri zapnutí satelitu, reboote a reštarte GUI. Pôvodné obrázky sa zálohujú a po odinštalovaní sa vrátia.")
META["enigma2-plugin-extensions-betlehem"] = ("Betlehem", "pohyblivý vianočný obraz na celú obrazovku",
   "Vianočný betlehem na celú obrazovku ako pohyblivý obraz: kamera pomaly prechádza scénou, hviezda žiari, hviezdy trblietajú, oheň sa mihoce a lampáš bliká. Hrá dookola, EXIT vráti TV. Spustenie z hlavného menu alebo z pluginov.")
META["enigma2-plugin-extensions-widgety"] = ("Widgety", "živé doplnky nad TV obrazom",
   "Malé živé widgety nad TV obrazom, ktoré ostanú aj po prepnutí kanála a skryjú sa v menu. Zložky: Vianočné stromčeky (20 animovaných stromčekov so živými náhľadmi) Teraz a potom (čo práve beží s ukazovateľom priebehu, čo ide ďalej a hodiny) Meniny (kto má dnes a zajtra meniny podľa slovenského kalendára, dva vzhľady) a Odpočítavanie (až 5 vlastných udalostí, napríklad Silvester, narodeniny či dovolenka). Veľkosti, rohy, odstup a priesvitnosť. Nastavenia: Pluginy → Widgety.")
META["enigma2-plugin-extensions-mojezdravie"] = ("Moje zdravie", "údaje z hodiniek so svietiacou postavou",
   "Hmotnosť, telesný tuk, BMI, tep, kroky a spánok z hodiniek (Samsung Health cez Health Connect a aplikáciu Life Dashboard Companion) so svietiacou animovanou postavou a týždennými grafmi. Spárovanie QR kódom na TV, údaje iba v domácej sieti a v satelite.")
META["enigma2-plugin-extensions-satladic"] = ("SatLadič", "nastavenie paraboly s mobilom",
   "Posiela kvalitu signálu z tunera (SNR v dB, sila, BER, zámok) cez domácu sieť do Android aplikácie SatLadič až 20× za sekundu. Mobil ukazuje veľké číslo, rezervu nad hranicou príjmu, graf, tón a vibrácie, takže parabolu dorovná jeden človek. Spárovanie PIN kódom na TV, z mobilu sa dá prelaďovať transpondéry. Spustenie: Pluginy → SatLadič.")
META["enigma2-plugin-extensions-strazca"] = ("Strážca", "záznam pamäte a výkonu – hľadanie spomalenia",
   "Každú minútu zapíše voľnú pamäť, obsadenie /tmp, pamäť a vlákna Enigmy, procesy, ktoré najviac zaťažujú procesor, teplotu a SNR. Pomáha zistiť, prečo obraz po čase začne trhať. Nič nemení. Záznam: /home/root/logs/strazca.csv, prehľad: Pluginy → Strážca.")
META["enigma2-plugin-extensions-unifisiet"] = ("UniFi sieť", "živá mapa domácej siete a rýchlosť internetu",
   "Farebná živá topológia siete UniFi: internet, brána, switche, Wi-Fi body a zariadenia, po čiarach tečú bodky podľa toho, koľko dát práve ide. Pri každom prvku rýchlosť a počet pripojených, slabý signál oranžovo, offline červeno. Meranie rýchlosti na bráne (ČERVENÉ), zoznam všetkých zariadení (ZELENÉ), história meraní a výpadkov (ŽLTÉ), graf za 24 h, najväčší odberatelia. Upozornenie nad TV na nové zariadenie a výpadok internetu. Pripojenie API kľúčom z UniFi (MODRÉ → Nastavenia).")
META["enigma2-plugin-extensions-vucontrol"] = ("VU+ Control", "fotky a videá z mobilu na TV (VU+ Control Pro)",
   "Doplnok k Android aplikácii VU+ Control Pro. Spáruje sa s mobilom PIN kódom na TV a potom ukáže fotky z mobilu na celú obrazovku (šípkami ďalšia, OK prezentácia) a pustí video priamo z mobilu bez kopírovania. Ovládač, kanály, EPG a signál apka berie z OpenWebif. Po inštalácii reštartuj GUI.")
ONLY = {"enigma2-plugin-extensions-mojezdravie": "Dominik Soós", "enigma2-plugin-extensions-unifisiet": "Dominik Soós", "enigma2-plugin-extensions-strazca": "Dominik Soós", "enigma2-bootlogo-dominik": "Dominik Soós", "enigma2-plugin-extensions-mojdom": "Dominik", "enigma2-plugin-extensions-menuanim": "Dominik"}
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
    name, short, about = META.get(pkg, (pkg, "", ""))
    index[pkg] = {"name": name, "short": short, "about": about, "version": fields["Version"], "changes": changes.get(pkg, {})}
    if pkg in ONLY:
        index[pkg]["only"] = ONLY[pkg]
txt = "\n\n".join(blocks) + "\n"
open(os.path.join(FEED, "Packages"), "w").write(txt)
with gzip.GzipFile(os.path.join(FEED, "Packages.gz"), "wb", mtime=0) as g:
    g.write(txt.encode())
json.dump(index, open(os.path.join(FEED, "index.json"), "w"), ensure_ascii=False, indent=1)
print(len(blocks), "balíkov")
