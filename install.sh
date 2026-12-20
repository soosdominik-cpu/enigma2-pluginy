#!/bin/sh
# Jednorazové nastavenie: nainštaluje plugin „Aktualizácie pluginov“ a zdroj aktualizácií.
# Použitie v PuTTY:  wget -qO- https://raw.githubusercontent.com/soosdominik-cpu/enigma2-pluginy/main/install.sh | sh
BASE=https://raw.githubusercontent.com/soosdominik-cpu/enigma2-pluginy/main/feed
set -e
cd /tmp
FILE=$(wget -qO- $BASE/Packages | awk '/^Package: enigma2-plugin-extensions-pluginupdater$/{f=1} f&&/^Filename:/{print $2; exit}')
[ -n "$FILE" ] || { echo "Nepodarilo sa načítať zoznam balíkov z GitHubu."; exit 1; }
wget -qO "/tmp/$FILE" "$BASE/$FILE"
opkg install --force-reinstall "/tmp/$FILE"
rm -f "/tmp/$FILE"
echo "Hotovo. Teraz reštartujte GUI:  init 4; sleep 3; init 3"
