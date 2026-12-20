# Enigma2 pluginy

Vlastné pluginy pre prijímače VU+ s OpenATV 7/8 (Python 3) a zdroj ich aktualizácií.

| Plugin | Popis |
|---|---|
| Počasie | Animované počasie s predpoveďou, radarom a teplotou z Netatmo |
| Farské oznamy | Oznamy farnosti Chmeľnica na celú obrazovku |
| Obec Chmeľnica | Vývoz odpadu, úradná tabuľa a aktuality obce |
| UniFi Protect | Kamery UniFi Protect |
| Môj dom | Ovládanie domu cez Homey – **aplikácia určená len pre používateľa Dominik** |
| Huawei FusionSolar | Fotovoltika |
| Filmová databáza | Filmy a seriály z TMDb |
| Kvalita streamu | Bitrate a kvalita programu |
| Moje pluginy pre VU | Obchod s pluginmi: nové pluginy, aktualizácie, odinštalovanie |

## Jednorazové nastavenie prijímača

```
wget -qO- https://raw.githubusercontent.com/soosdominik-cpu/enigma2-pluginy/main/install.sh | sh
init 4; sleep 3; init 3
```

Potom stačí otvoriť **Pluginy → Moje pluginy pre VU**. Nové verzie sa ponúknu aj samy počas sledovania TV.

Prístupové kľúče (Homey, UniFi, FusionSolar…) nie sú súčasťou balíkov – ukladajú sa len v nastaveniach prijímača.
