# Tomy: telo s ramienkom (2 motorčeky)

`tomy-telo.scad` je model pre OpenSCAD, `stl/` sú diely už otočené na tlač. Súbor potrebuje vedľa seba priečinok `hlava`.

## Pred tlačou odmeraj motorčeky
Lacné kusy sa líšia. Počítal som s MG996R: telo 40,7 × 20 mm, diery 49,5 × 10 mm. SG90: telo 22,7 × 12,2 mm, diery 28 mm od seba.

## Tlač
PLA, tryska 0,4, 3 steny, výplň 15 %, bez podpier. Vrstva 0,28, diely 16 až 20 vrstva 0,2 a výplň 40 %. Spolu asi 535 g a 27 hodín.

| Diel | Farba | Kusov |
|---|---|---|
| 14 skrinka tela, 20 doraz | čierna | po 1 |
| 15 rám, 19 rúrka, 21 šmykľavka | sivá | po 1 |
| 16 ramienko, 23 hrudný panel | akcent | po 1 |
| 17 miska | biela | 1 |
| 18 veľké koleso | hocijaká | 1 |
| 22 noha | akcent | 2 |

## Materiál
- M4 × 60 s poistnou maticou a 1 podložkou: os ramienka
- M3 × 16: 4 ks (nohy, rám a skrinka naraz)
- M3 × 12: 8 ks a 4 matice (motorček hodu, doraz)
- M3 × 10: 4 ks (šmykľavka)
- M3 × 8: 2 ks a 2 matice (hrudný panel)
- M3 × 8 so zápustnou hlavou: 2 ks a 2 matice (miska)
- M2 × 8 do plastu: 4 ks (koleso na okrúhlu páku motorčeka)
- drôt 1 mm, asi 8 cm (krk), tlačidlo do diery 12 mm
- guma 3 mm (14 × 30 mm) na doraz, filc na dno misky a na opierku

## Skladanie
1. Z okna rámu odpíľ stĺpik v tvare Y (len drží mostík pri tlači) a zabrús ho. Motorček MG996R vlož zvonka a priskrutkuj.
2. Koleso priskrutkuj na okrúhlu páku a nasaď na motorček, zubami k osi ramienka.
3. Ramienko a rúrku navleč na os M4. Musí sa točiť voľne. Potom misku a filc.
4. Na spodok dorazu nalep gumu a doraz priskrutkuj medzi bočnice.
5. Priskrutkuj šmykľavku. **Teraz sa dá hod skúšať na stole, bez tela.**
6. SG90 priskrutkuj zospodu do rohu skrinky. Hlavu vlož krkom do diery a zospodu priskrutkuj krúžok. Drôtom spoj páku SG90 (16 mm) s dierkou na krúžku, 49,6 mm medzi dierkami.
7. Skrinku s hlavou nasuň zhora na rám a zospodu stiahni skrutkami cez nohy.

## Hod (výpočet, treba overiť)
Asi 2 m/s, náraz do gumy asi 45 N. Keď žuvačka letí nízko, daj hrubšiu gumu: ramienko zastane skôr a hodí strmšie. Pri slabom kuse serva môže žuvačka škrtnúť o spodok papule.
