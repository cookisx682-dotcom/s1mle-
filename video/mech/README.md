# My First Mech

40-sekundový 3D film: od kalkulačky až po prvý krok vlastného mecha. 16:9, 24 fps, hudba a efekty bez hovoreného slova.

| Priečinok | Čo v ňom je |
| --- | --- |
| `blender/` | scény, postavy, kamery a animácia |
| `assets/` | náčrt, obrazovky, písma a textúry |
| `sound.py` | hudba a zvukové efekty |
| `film/` | popisy, záverečný text a spojenie filmu |
| `4k/` | render v 4K na počítači s grafickou kartou |

## Ako vznikne film

```bash
python blender/shots.py s01 render snimky 1 72   # jedna scéna, pokračuje kde skončila
python sound.py film/assets/score.wav            # zvuk
python film/cut.py snimky                        # spojí snímky
cd .. && npx hyperframes render mech/film -f 24 -o film.mp4
```

Scény sú v `blender/shots.py` (s01 až s12) a `blender/more.py` (a01 až b02). Poradie vo filme je v `film/cut.py`.

Treba Python s balíkmi `bpy` 5.3, `numpy`, `scipy` a `pillow`.
