# Just Grow, deň 1: farma

Dnes spravíš základ hry: farmár chodí, zasadí mrkvu, počká, kým vyrastie, pozbiera ju a predá. O čom je celá hra, je v [NAPAD.md](../NAPAD.md).

![Chata](obrazky/1.png)
![Skleník](obrazky/2.png)
![Výkup](obrazky/3.png)

V priečinku `hotovo/` je celý projekt. Keď sa zasekneš, otvor ho v Godote a porovnaj so svojím.

**Potrebuješ:**
- Godot 4.7 (*Standard*) z https://godotengine.org/download/linux. Neinštaluje sa: zip rozbaľ, súboru povoľ spustenie (pravý klik → Vlastnosti → Povolenia) a otvor ho.
- Obrázky: stiahni [obrazky-do-hry.zip](obrazky-do-hry.zip) a rozbaľ.

## 3 slová, ktoré treba vedieť

| Slovo | Čo to je |
|---|---|
| **Uzol** (node) | Jedna vec v hre: obrázok, text, kamera |
| **Scéna** (scene) | Viac uzlov spolu v jednom súbore: napríklad farmár |
| **Skript** (script) | Text, ktorý hovorí uzlu, čo má robiť |

Vľavo je **Scene** (zoznam uzlov), vpravo **Inspector** (nastavenia vybraného uzla), dole vľavo **FileSystem** (súbory). Uzol pridáš cez **+** alebo `Ctrl+A`, premenuješ cez `F2`. Skript pridáš tak, že klikneš na uzol a potom na ikonu **zvitku s pluskom**.

## 1. Projekt a klávesy

1. **Create** → názov `Just Grow` → Renderer **Compatibility** → **Create**.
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
| `vlavo` | A |
| `vpravo` | D |
| `pouzi` | E |

## 2. Farmár

1. **Scene → New Scene** → **Other Node** → `CharacterBody2D`. Premenuj ho na `Hrac`.
2. Poskladaj pod ním toto. Na názvoch záleží, skript ich hľadá:

```
Hrac                    (CharacterBody2D)
├─ Obrazok              (Sprite2D)
├─ CollisionShape2D
├─ Camera2D
└─ Sneh                 (CPUParticles2D)
```

3. Nastav v Inspectore:

| Uzol | Nastavenie |
|---|---|
| `Obrazok` | Texture `farmar.png` · Animation → Hframes `4` |
| `CollisionShape2D` | Shape: New RectangleShape2D, Size `14, 38` |
| `Camera2D` | Limit: Left `0`, Top `0`, Right `1280`, Bottom `270` · Position Smoothing → Enabled |
| `Sneh` | Position `0, -210` · Amount `90` · Lifetime `6` · Preprocess `6` · Texture `vlocka.png` · Emission Shape `Rectangle`, Rect Extents `320, 5` · Direction `-0.3, 1` · Spread `15` · Gravity `0, 0` · Initial Velocity Min `30`, Max `55` |

   *Hframes 4 znamená, že v obrázku sú štyri kroky vedľa seba. Sneh visí nad hráčom, takže sneží všade, kam ide.*

4. Ulož (`Ctrl+S`) ako `hrac.tscn` a pridaj skript `hrac.gd`. Zmaž, čo tam je, a vlož:

```gdscript
extends CharacterBody2D

# Tieto čísla môžeš meniť a skúšať, čo to spraví.
const RYCHLOST = 110.0
const SKOK = 260.0

var peniaze = 10
var mrkvy = 0
var cas = 0.0


# Spúšťa sa 60-krát za sekundu.
func _physics_process(delta):
	# 1. Gravitácia a skok
	if not is_on_floor():
		velocity += get_gravity() * delta
	elif Input.is_action_just_pressed("ui_accept"):
		velocity.y = -SKOK

	# 2. Chôdza: A je -1, D je 1, nič je 0
	var smer = Input.get_axis("vlavo", "vpravo")
	velocity.x = smer * RYCHLOST

	# 3. Otočenie obrázka a kroky
	if smer != 0:
		$Obrazok.flip_h = smer < 0
		cas += delta
		$Obrazok.frame = int(cas * 9) % 4
	else:
		$Obrazok.frame = 0

	move_and_slide()
	position.x = clamp(position.x, 20, 1105)
```

## 3. Záhon

1. **Scene → New Scene** → **Other Node** → `Area2D`. Premenuj ho na `Zahon`.
   *Area2D = oblasť, ktorá vie, kto v nej stojí.*
2. Poskladaj a nastav:

| Uzol pod `Zahon` | Typ | Nastavenie |
|---|---|---|
| `Obrazok` | Sprite2D | Texture `zahon.png` · Hframes `4` |
| `CollisionShape2D` | CollisionShape2D | Shape: New RectangleShape2D, Size `24, 40` |
| `Napoveda` | Label | Horizontal Alignment `Center` · Size `120, 16` · Position `-60, -58` · Theme Overrides: Font Size `10`, Outline Size `5`, Font Outline Color `231a2b` |

   *Size a Position pri texte nájdeš v Layout → Transform.*

3. Ulož ako `zahon.tscn` a pridaj skript `zahon.gd`:

```gdscript
extends Area2D

const CENA_SEMENA = 2
const CAS_RASTU = 4.0
const NAPOVEDY = ["E zasadiť (2 $)", "rastie...", "rastie...", "E pozbierať"]

var faza = 0  # 0 prázdny, 1 klíčok, 2 rastie, 3 zrelý
var cas = 0.0


func _process(delta):
	# 1. Rast: po 4 sekundách ďalšia fáza
	if faza == 1 or faza == 2:
		cas += delta
		if cas > CAS_RASTU:
			faza += 1
			cas = 0

	# 2. Stojí pri mne hráč?
	$Napoveda.visible = false
	for kto in get_overlapping_bodies():
		if kto.name == "Hrac":
			$Napoveda.visible = true
			if Input.is_action_just_pressed("pouzi"):
				pouzi(kto)

	# 3. Obrázok a text podľa fázy
	$Obrazok.frame = faza
	$Napoveda.text = NAPOVEDY[faza]


func pouzi(hrac):
	if faza == 0 and hrac.peniaze >= CENA_SEMENA:
		hrac.peniaze -= CENA_SEMENA
		faza = 1
	elif faza == 3:
		hrac.mrkvy += 1
		faza = 0
```

## 4. Svet

1. **Scene → New Scene** → **2D Scene**. Premenuj uzol na `Svet`.
2. Poskladaj toto v tomto poradí:

```
Svet                    (Node2D)
├─ Pozadie              (Sprite2D)
├─ Zem                  (StaticBody2D)
│  └─ CollisionShape2D
├─ Zahon                (potiahni zahon.tscn, potom 3× Ctrl+D)
├─ Zahon2
├─ Zahon3
├─ Zahon4
├─ Vykup                (Area2D)
│  ├─ CollisionShape2D
│  └─ Napoveda          (Label)
├─ Hrac                 (potiahni hrac.tscn)
└─ Obrazovka            (CanvasLayer)
   └─ Napis             (Label)
```

3. Nastav v Inspectore:

| Uzol | Nastavenie |
|---|---|
| `Pozadie` | Texture `pozadie.png` · Offset → Centered **vypnúť** |
| `Zem` | Position `640, 246` |
| `CollisionShape2D` pod `Zem` | RectangleShape2D, Size `1280, 48` |
| Záhony | Position `600, 196` · `652, 196` · `704, 196` · `756, 196` |
| `Vykup` | Position `997, 200` |
| `CollisionShape2D` pod `Vykup` | RectangleShape2D, Size `60, 40` |
| `Napoveda` pod `Vykup` | Text `E predať mrkvu (5 $)` · Horizontal Alignment `Center` · Size `200, 16` · Position `-100, -76` · Font Size `10`, Outline Size `5`, Outline Color `231a2b` |
| `Hrac` | Position `400, 200` · Ordering → Z Index `1` |
| `Napis` | Position `8, 6` · Font Size `14`, Outline Size `5`, Outline Color `231a2b` |

4. Ulož ako `svet.tscn`. Uzlu `Vykup` pridaj skript `vykup.gd`:

```gdscript
extends Area2D

const CENA_MRKVY = 5
const HLASKY = [
	"Zase mrkva? No dobre.",
	"Los sa na teba pýtal.",
	"Nemáš niečo... zelenšie?",
	"Ja som tu nikdy nebol, jasné?",
	"V zime mrkva. Podozrivé.",
]


func _ready():
	body_exited.connect(odisiel)


func _process(_delta):
	$Napoveda.visible = false
	for kto in get_overlapping_bodies():
		if kto.name == "Hrac":
			$Napoveda.visible = true
			if Input.is_action_just_pressed("pouzi"):
				predaj(kto)


# Predá všetko naraz a predavač niečo povie.
func predaj(hrac):
	if hrac.mrkvy == 0:
		$Napoveda.text = "S prázdnymi rukami? Choď preč."
		return
	hrac.peniaze += hrac.mrkvy * CENA_MRKVY
	hrac.mrkvy = 0
	$Napoveda.text = HLASKY.pick_random()


# Keď hráč odíde, text sa vráti na začiatok.
func odisiel(_kto):
	$Napoveda.text = "E predať mrkvu (5 $)"
```

5. Uzlu `Svet` pridaj skript `svet.gd`:

```gdscript
extends Node2D


func _process(_delta):
	$Obrazovka/Napis.text = str($Hrac.peniaze) + " $\nMrkvy: " + str($Hrac.mrkvy)
```

## 5. Hraj

Stlač **F5** → **Select Current** (musíš mať otvorený `svet.tscn`).

**Ovládanie:** A a D chôdza · medzerník skok · E zasadiť, pozbierať, predať · F8 vypne hru

## Keď niečo nejde

| Problém | Oprava |
|---|---|
| Farmár prepadne cez zem | `Zem` nemá CollisionShape2D alebo má zlú Size |
| Vidím štyroch farmárov naraz | `Obrazok` → Hframes má byť `4` |
| Svet je posunutý | `Pozadie` → vypni **Centered** |
| E nič nerobí | V Input Map chýba `pouzi` alebo sa hráč nevolá `Hrac` |
| `Node not found` | Uzol sa volá inak ako v zozname |

## Skús sám

Toto je najdôležitejšia časť. Zmeň, spusti, pozri sa, čo sa stalo:

1. V `zahon.gd` zmeň `CAS_RASTU` na `0.5`.
2. Vo `vykup.gd` zmeň `CENA_MRKVY` na `50`. Si boháč.
3. Do `HLASKY` pridaj vlastnú hlášku. Nezabudni na úvodzovky a čiarku.
4. V `zahon.gd` zmeň `hrac.mrkvy += 1` na `+= 3`.
5. Pridaj piaty záhon pred skleník.

**Deň 2:** noc, drzý los, vlci, ploty a pasce.
