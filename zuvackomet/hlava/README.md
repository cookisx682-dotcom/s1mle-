# Tomy: hlava

`tomy-hlava.scad` je tá istá hlava ako kód pre OpenSCAD (rozmery hore sa dajú meniť). `tomy-hlava.blend` je model (Blender 5.1+), `stl/` sú diely už otočené na tlač, `hlava.py` ich vyrobí nanovo a `fyzika.py` počíta hod.

## Tlač
PLA, tryska 0,4, vrstva 0,28 (0,2 pre krajší povrch), 3 steny, výplň 15 %, **bez podpier**. Skrupine daj brim 4 mm. Slicer: asi 475 g a 24 hodín pri pomalšom nastavení.

| Diel | Farba | Kusov |
|---|---|---|
| 01 skrupina, 02 tvár, 03 svetelný box, 07 dno s krkom | čierna | po 1 |
| 05 zrenička | čierna | 2 |
| 04 oko | biela | 2 |
| 06 papuľa | biela | 1 |
| 09 anténka, 12 kryt očí, 13 bočný panel Ľ a P | akcent | po 1 |
| 08 krúžok, 10 veko | sivá | po 1 |
| 11 ucho | sivá | 2 |

## Spojovací materiál
M3 × 12: 8 ks (4 rohy tváre, 4 svetelný box). M3 × 10: 8 ks (4 dno, 4 krúžok). M3 × 8: 9 ks (4 panely, 4 uši, 1 anténka). Matica M3: 4 ks (panely zvnútra). Podložka Ø 12: 1 ks (anténka).

## Skladanie
1. LED pásik do boxu: v každom oku 2 × 2 LED, okolo papule 5 + 3 + 5 + 3. Spolu 24.
2. Biele diely vlož zozadu do tváre, prilož box a skrutkami M3 × 12 stiahni (horné dve idú cez kryt očí). Lepidlo netreba.
3. Panely, uši a anténku priskrutkuj na skrupinu. Potom tvár zpredu a dno zospodu.
4. Krk vlož do diery tela (polomer 64,5 mm) a zospodu priskrutkuj krúžok. Drôtik od SG90 ide do dierky na krúžku.

## Fyzika v číslach
Všetko je výpočet z katalógových hodnôt, treba ho overiť skúškou.
- Hod asi 2 m/s. Najlepšie 15 až 20 cm od úst, ústa asi 1 až 3 cm nad stredom papule.
- Ramienko musí naraziť do mäkkej podložky aspoň 2 mm. Bez nej vychádza ohyb asi 90 MPa, PLA vydrží asi 50.
- Hlava sa otáča o ±15°, SG90 na to potrebuje asi štvrtinu sily.
- PLA mäkne okolo 55 až 60 °C: nenechávať v aute ani na slnku.
