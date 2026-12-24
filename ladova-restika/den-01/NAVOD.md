# Ľadová reštika, deň 1: ponor pod ľad

**O čom je hra:** Zdedil si chatu na zamrznutom jazere v horách a v nej rybaciu reštauráciu. Cez deň sa potápaš cez dieru v ľade a lovíš, večer z úlovku varíš hosťom. Voda je ľadová, takže ti dochádza teplo. A úplne dole niečo spí.

Dnes spravíš ponor: plávanie, ryby, teplo, tmu v hĺbke a nosenie rýb do chaty.

![Diera v ľade](obrazky/1-diera.png)
![Lov](obrazky/2-lov.png)
![Hĺbka](obrazky/3-hlbka.png)

V priečinku `hotovo/` je celý projekt. Keď sa zasekneš, otvor ho v Godote a porovnaj so svojím.

**Potrebuješ:**
- Godot 4.7 (*Standard*) z https://godotengine.org/download/linux. Neinštaluje sa: zip rozbaľ, súboru povoľ spustenie (pravý klik → Vlastnosti → Povolenia) a otvor ho.
- Obrázky: stiahni [obrazky-do-hry.zip](obrazky-do-hry.zip) a rozbaľ.

## 3 slová, ktoré treba vedieť

| Slovo | Čo to je |
|---|---|
| **Uzol** (node) | Jedna vec v hre: obrázok, svetlo, text |
| **Scéna** (scene) | Viac uzlov spolu v jednom súbore: napríklad potápač |
| **Skript** (script) | Text, ktorý hovorí uzlu, čo má robiť |

Vľavo je **Scene** (zoznam uzlov), vpravo **Inspector** (nastavenia vybraného uzla), dole vľavo **FileSystem** (súbory). Uzol pridáš cez **+** alebo `Ctrl+A`, premenuješ cez `F2`.

## 1. Projekt a klávesy

1. **Create** → názov `Ladova restika` → Renderer **Compatibility** → **Create**.
2. Rozbalený priečinok `obrazky` potiahni myšou do **FileSystem**.
3. **Project → Project Settings**, zapni **Advanced Settings** a nastav:

| Kde | Nastavenie | Hodnota |
|---|---|---|
| Display → Window | Viewport Width / Height | `480` / `270` |
| Display → Window | Window Width / Height Override | `1440` / `810` |
| Display → Window | Stretch → Mode | `canvas_items` |
| Rendering → Textures | Default Texture Filter | `Nearest` (pixely ostanú ostré) |

4. V tom istom okne otvor **Input Map**. Hore napíš názov, daj **Add**, potom **+** pri ňom a stlač kláves:

| Názov | Kláves |
|---|---|
| `hore` | W |
| `dole` | S |
| `vlavo` | A |
| `vpravo` | D |

## 2. Potápač

1. **Scene → New Scene** → **Other Node** → `CharacterBody2D`. Premenuj ho na `Hrac`.
2. Poskladaj pod ním toto. Na názvoch záleží, skript ich hľadá:

```
Hrac                    (CharacterBody2D)
├─ Obrazok              (Sprite2D)
├─ CollisionShape2D
├─ Camera2D
├─ Svetlo               (PointLight2D)
└─ Bubliny              (CPUParticles2D)
```

3. Nastav v Inspectore:

| Uzol | Nastavenie |
|---|---|
| `Hrac` | Motion Mode `Floating` (vo vode nie je podlaha) |
| `Obrazok` | Texture `potapac.png` · Animation → Hframes `2` |
| `CollisionShape2D` | Shape: New RectangleShape2D, Size `30, 16` |
| `Camera2D` | Limit: Left `0`, Top `0`, Right `960`, Bottom `720` · Position Smoothing → Enabled |
| `Svetlo` | Texture `svetlo.png` · Color `ffe8b0` |
| `Bubliny` | Amount `6` · Lifetime `2` · Texture `bublina.png` · Direction `0, -1` · Spread `20` · Gravity `0, -40` · Initial Velocity Min `10`, Max `20` |

   *Hframes 2 znamená, že v obrázku sú dva kroky vedľa seba. Limity kamery ju držia vnútri jazera.*

4. Ulož (`Ctrl+S`) ako `hrac.tscn`.
5. Klikni na `Hrac`, potom na ikonu **zvitku s pluskom** (Attach Script), názov `hrac.gd`, **Create**. Zmaž, čo tam je, a vlož:

```gdscript
extends CharacterBody2D

# Tieto čísla môžeš meniť a skúšať, čo to spraví.
const RYCHLOST = 110.0
const MIESTA_V_SIETKE = 4
const CHLADNUTIE = 3.0
const DIERA = Vector2(520, 178)

var sietka = []
var teplo = 100.0
var cas = 0.0


# Spúšťa sa 60-krát za sekundu.
func _physics_process(delta):
	# 1. Plávanie: lerp znamená "pomaly sa priblíž", preto to vo vode kĺže
	var smer = Input.get_vector("vlavo", "vpravo", "hore", "dole")
	velocity = velocity.lerp(smer * RYCHLOST, 3 * delta)
	move_and_slide()

	# 2. Hranice jazera
	position.x = clamp(position.x, 20, 940)
	position.y = clamp(position.y, 178, 690)

	# 3. Obrázok: otočenie a kopanie nohami
	if smer.x != 0:
		$Obrazok.flip_h = smer.x < 0
	cas += delta * (8 if smer != Vector2.ZERO else 2)
	$Obrazok.frame = int(cas) % 2

	# 4. Teplo: čím hlbšie, tým rýchlejšie mrzneš
	if pri_diere():
		teplo = min(teplo + 50 * delta, 100)
	else:
		var hlbka = (position.y - 170) / 520
		teplo -= CHLADNUTIE * (1 + hlbka) * delta
	if teplo <= 0:
		zamrzol()


func pri_diere():
	return position.distance_to(DIERA) < 35


# Vytiahnu ťa na ľad, ale o ryby v sieťke prídeš.
func zamrzol():
	sietka.clear()
	teplo = 100
	position = DIERA
	velocity = Vector2.ZERO


# Toto zavolá ryba, keď sa jej dotkneš.
func chyt(druh):
	if sietka.size() < MIESTA_V_SIETKE:
		sietka.append(druh)
		return true
	return false
```

## 3. Ryba

1. **Scene → New Scene** → **Other Node** → `Area2D`. Premenuj ju na `Ryba`.
   *Area2D = oblasť, ktorá zistí, že sa jej niekto dotkol.*
2. Pridaj pod ňu **Sprite2D**, premenuj na `Obrazok`, Texture `ostriez.png`, Hframes `2`.
3. Pridaj pod ňu **CollisionShape2D** → New CircleShape2D → Radius `8`.
4. Ulož ako `ryba.tscn` a pridaj jej skript `ryba.gd`:

```gdscript
extends Area2D

# Ako hlboko každá ryba žije (od, do) a ako rýchlo pláva.
const RYBY = {
	"ostriez": {"od": 210, "do": 340, "rychlost": 30},
	"pstruh": {"od": 340, "do": 520, "rychlost": 55},
	"sumec": {"od": 540, "do": 670, "rychlost": 20},
}

var druh = ""
var smer = 1
var cas = 0.0


# Pri vzniku si náhodne vyberie druh, miesto a smer.
func _ready():
	druh = RYBY.keys().pick_random()
	$Obrazok.texture = load("res://obrazky/" + druh + ".png")
	position = Vector2(randf_range(150, 800), randf_range(RYBY[druh]["od"], RYBY[druh]["do"]))
	smer = [-1, 1].pick_random()
	cas = randf_range(0, 10)
	body_entered.connect(dotyk)


func _physics_process(delta):
	cas += delta
	position.x += smer * RYBY[druh]["rychlost"] * delta
	position.y += sin(cas * 2) * 6 * delta
	if position.x < 140:
		smer = 1
	if position.x > 810:
		smer = -1
	$Obrazok.flip_h = smer < 0
	$Obrazok.frame = int(cas * 5) % 2


func dotyk(kto):
	if kto.has_method("chyt") and kto.chyt(druh):
		queue_free()
```

## 4. Svet

1. **Scene → New Scene** → **2D Scene**. Premenuj uzol na `Svet`.
2. Poskladaj toto v tomto poradí:

```
Svet                    (Node2D)
├─ Pozadie              (Sprite2D)
├─ Tma                  (CanvasModulate)
├─ Hrac                 (potiahni sem hrac.tscn z FileSystem)
└─ Obrazovka            (CanvasLayer)
   ├─ Ram               (ColorRect)
   ├─ Teplo             (ColorRect)
   └─ Napis             (Label)
```

3. Nastav v Inspectore:

| Uzol | Nastavenie |
|---|---|
| `Pozadie` | Texture `pozadie.png` · Offset → Centered **vypnúť** |
| `Hrac` | Position `520, 178` · Ordering → Z Index `1` |
| `Ram` | Color `1b1a33` · Size `104, 12` · Position `8, 8` |
| `Teplo` | Color `f0702e` · Size `100, 8` · Position `10, 10` |
| `Napis` | Position `8, 22` · Theme Overrides: Font Size `12`, Outline Size `5`, Font Outline Color `1b1a33` |

   *Obrazovka je vrstva, ktorá sa nehýbe s kamerou. Size a Position nájdeš v Layout → Transform.*

4. Ulož ako `svet.tscn` a uzlu `Svet` pridaj skript `svet.gd`:

```gdscript
extends Node2D

const RYBA = preload("res://ryba.tscn")
const POCET_RYB = 16

var v_chate = 0


func _ready():
	for i in POCET_RYB:
		add_child(RYBA.instantiate())


func _process(_delta):
	# 1. Pri diere vyložíš ryby do chaty a do jazera priplávajú nové
	if $Hrac.pri_diere() and $Hrac.sietka.size() > 0:
		for i in $Hrac.sietka.size():
			add_child(RYBA.instantiate())
		v_chate += $Hrac.sietka.size()
		$Hrac.sietka.clear()

	# 2. Čím hlbšie, tým väčšia tma
	var hlbka = clamp(($Hrac.position.y - 200) / 450, 0, 1)
	$Tma.color = Color.WHITE.lerp(Color(0.45, 0.5, 0.7), hlbka)
	$Hrac/Svetlo.energy = hlbka * 1.3

	# 3. Nápisy a pásik tepla
	$Obrazovka/Teplo.size.x = $Hrac.teplo
	$Obrazovka/Napis.text = "Sieťka: " + str($Hrac.sietka.size()) + " / " + str($Hrac.MIESTA_V_SIETKE) + "\nV chate: " + str(v_chate)
```

## 5. Hraj

Stlač **F5** → **Select Current** (musíš mať otvorený `svet.tscn`).

**Ovládanie:** WASD plávanie · F8 vypne hru

- Rybu chytíš dotykom, do sieťky sa zmestia 4.
- Pri diere sa zohreješ a ryby sa vyložia do chaty.
- Keď ti dôjde teplo, zamrzneš a o ryby v sieťke prídeš.

## Keď niečo nejde

| Problém | Oprava |
|---|---|
| Všetko je rozmazané | Default Texture Filter → `Nearest` |
| Vidím dvoch potápačov naraz | `Obrazok` → Hframes má byť `2` |
| Jazero je posunuté | `Pozadie` → vypni **Centered** |
| `The InputMap action "hore" doesn't exist` | Preklep v názve v Input Map |
| `Node not found` | Uzol sa volá inak ako v zozname |

## Skús sám

Toto je najdôležitejšia časť. Zmeň, spusti, pozri sa, čo sa stalo:

1. V `hrac.gd` zmeň `RYCHLOST` na `250`.
2. Pri plávaní zmeň `3 * delta` na `0.8 * delta`. Kĺžeš sa ako po ľade.
3. `CHLADNUTIE` daj na `10`. Stihneš sa vrátiť?
4. V `svet.gd` zmeň `POCET_RYB` na `80`.
5. Nakresli vlastnú rybu: 64×20 pixelov, dva obrázky vedľa seba (zadarmo na piskelapp.com). Ulož ju do `obrazky` ako `stuka.png` a do `RYBY` v `ryba.gd` pridaj riadok pre `"stuka"`.

## Plán

- **Deň 2:** harpúna na myš, ryby utekajú a každá má inú cenu
- **Deň 3:** večer v reštike: hostia, varenie a podávanie
- **Deň 4:** peniaze a vylepšenia: teplejší oblek, väčšia sieťka, lampa
- **Deň 5:** príbeh a to, čo spí na dne
