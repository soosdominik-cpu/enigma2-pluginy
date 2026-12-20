#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Jednorazové nastavenie Netatmo účtu pre plugin Počasie (spúšťa sa v PuTTY na prijímači):

    python3 /usr/lib/enigma2/python/Plugins/Extensions/Pocasie/netatmo_login.py

Spýta sa na Client ID, Client secret a Refresh token z dev.netatmo.com, overí pripojenie,
vyberie vonkajší modul a prepne Počasie na zdroj „Netatmo účet“. Údaje sa uložia len do
/etc/enigma2/pocasie_netatmo.json (prístup len pre root).
"""
import getpass
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import weather as Wx  # noqa: E402


def mask(v):
    return "%s…%s  (%d znakov)" % (v[:4], v[-4:], len(v)) if len(v) > 10 else "(%d znakov – príliš krátke?)" % len(v)


def ask(label, secret=False):
    while True:
        v = (getpass.getpass(label) if secret else input(label)).strip().strip("'\"").strip()
        if not v:
            print("  (prázdne – skús znova, Ctrl+C = zrušiť)")
            continue
        if secret:
            print("  vložené: %s" % mask(v))
            if input("  Sedí to? [Enter = áno, n = zadať znova] ").strip().lower().startswith("n"):
                continue
        return v


def main():
    print("\nPočasie – nastavenie Netatmo účtu")
    print("Údaje nájdeš na https://dev.netatmo.com → My apps → tvoja aplikácia.")
    print("Refresh token vygeneruješ v časti „Token generator“ s oprávnením read_station.\n")
    cid = ask("Client ID:      ")
    sec = ask("Client secret:  ", secret=True)
    if sec == cid:
        print("  POZOR: Client secret je rovnaký ako Client ID – asi sa vložila stará schránka. Skopíruj secret znova.")
        sec = ask("Client secret:  ", secret=True)
    ref = ask("Refresh token:  ", secret=True)
    if "|" not in ref:
        print("  Upozornenie: refresh token od Netatmo má zvyčajne tvar „…|…“ (so zvislou čiarou). Skontroluj, či si nevložil Access token.")
    nc = Wx.NetatmoCloud()
    nc.set_credentials(cid, sec, ref)
    try:
        os.remove(os.path.join(Wx.CACHE_DIR, "netatmo.json"))
    except OSError:
        pass
    print("\nPripájam sa k Netatmo…")
    try:
        mods = nc.stations(0)
    except Wx.WeatherError as e:
        print("CHYBA: %s" % e)
        if "Client" in str(e):
            print("Tip: na dev.netatmo.com skopíruj Client secret znova (celý, bez medzier). Ak pracuješ cez TeamViewer,")
            print("skontroluj, či sa schránka preniesla – kontrola „vložené: …“ musí sedieť so začiatkom a koncom secretu.")
        print("Skontroluj údaje a spusti príkaz znova.")
        return 1
    temps = [m for m in mods if m.get("temp") is not None]
    if not temps:
        print("Pripojenie funguje, ale účet nemá žiadny teplomer.")
        return 1
    print("Nájdené teplomery:")
    for i, m in enumerate(temps, 1):
        print("  %d) %s · %s (%s): %.1f °C" % (i, m["station"], m["name"], Wx.NT_TYPES.get(m["type"], m["type"]), m["temp"]))
    best = Wx.NetatmoCloud.outdoor_module(temps) or temps[0]
    if len(temps) > 1:
        v = input("Ktorý je vonku? [Enter = %s] " % best["name"]).strip()
        if v.isdigit() and 1 <= int(v) <= len(temps):
            best = temps[int(v) - 1]
    Wx.write_conf_value("nt_module", best["id"])
    Wx.write_conf_value("out_source", "netatmo")
    print("\nHotovo ✓  Počasie bude brať vonkajšiu teplotu z: %s · %s (%.1f °C)." % (best["station"], best["name"], best["temp"]))
    print("Prihlásenie sa bude obnovovať samo. Stačí znova otvoriť Počasie (reštart GUI netreba).")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nZrušené.")
        sys.exit(1)
