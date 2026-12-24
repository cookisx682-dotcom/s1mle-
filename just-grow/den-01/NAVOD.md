# Just Grow, deň 1: farma

Dnes spravíš základ hry: farmár chodí po snehu, zasadí mrkvu, počká, kým vyrastie, pozbiera ju a predá. Klávesom B otvorí kreslený batoh. O čom je celá hra, je v [NAPAD.md](../NAPAD.md).

![Farma pri ohni](obrazky/1.png)
![Výkup](obrazky/2.png)
![Batoh](obrazky/3.png)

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
| Display → Window | Viewport Width / Height | `384` / `216` |
| Display → Window | Window Width / Height Override | `1152` / `648` |
| Display → Window | Stretch → Mode | `canvas_items` |
| Rendering → Textures | Default Texture Filter | `Nearest` (pixely ostanú ostré) |

4. V tom istom okne otvor **Input Map**. Hore napíš názov, daj **Add**, potom **+** pri ňom a stlač kláves:

| Názov | Kláves |
|---|---|
| `vlavo` | A |
| `vpravo` | D |
| `hore` | W |
| `dole` | S |
| `pouzi` | E |
| `batoh` | B |

## Ako vzniká hĺbka

Celý trik je v jednom pravidle: **nula každej veci je pri jej nohách.** Obrázok preto cez **Offset** posúvame hore a kolízia je len malý obdĺžnik dole. Uzol `Svet` potom sám kreslí veci, ktoré sú nižšie, navrch. Preto sa dá schovať za strom aj postaviť pred neho.

Offset nájdeš pri Sprite2D v časti **Offset → Offset**.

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
| `Hrac` | Motion Mode `Floating` (pri pohľade zhora nie je zem ani gravitácia) |
| `Obrazok` | Texture `farmar.png` · Offset `0, -16` · Animation → Hframes `8` |
| `CollisionShape2D` | Shape: New RectangleShape2D, Size `14, 8` · Position `0, -4` |
| `Camera2D` | Limit: Left `0`, Top `0`, Right `720`, Bottom `480` · Position Smoothing → Enabled |
| `Sneh` | Position `0, -150` · Z Index `5` · Amount `70` · Lifetime `7` · Preprocess `7` · Texture `vlocka.png` · Emission Shape `Rectangle`, Rect Extents `260, 5` · Direction `-0.3, 1` · Spread `15` · Gravity `0, 0` · Initial Velocity Min `30`, Max `55` · Scale Amount Min `0.5` |

   *Hframes 8 znamená, že v obrázku je osem farmárov vedľa seba: štyri kroky spredu a štyri zozadu.*

4. Ulož (`Ctrl+S`) ako `hrac.tscn` a pridaj skript `hrac.gd`. Zmaž, čo tam je, a vlož:

```gdscript
extends CharacterBody2D

# Tieto čísla môžeš meniť a skúšať, čo to spraví.
const RYCHLOST = 90.0

var peniaze = 0
var semena = 6
var mrkvy = 0
var cas = 0.0
var chrbtom = false


# Spúšťa sa 60-krát za sekundu.
func _physics_process(delta):
	# 1. Chôdza do všetkých strán
	var smer = Input.get_vector("vlavo", "vpravo", "hore", "dole")
	velocity = smer * RYCHLOST
	move_and_slide()
	position.x = clamp(position.x, 15, 705)
	position.y = clamp(position.y, 60, 470)

	# 2. Otočenie: hore ukáže chrbát, dole tvár
	if smer.x != 0:
		$Obrazok.flip_h = smer.x < 0
	if smer.y != 0:
		chrbtom = smer.y < 0

	# 3. Kroky: obrázky 0 až 3 sú spredu, 4 až 7 zozadu
	var krok = 0
	if smer != Vector2.ZERO:
		cas += delta
		krok = int(cas * 9) % 4
	$Obrazok.frame = krok + (4 if chrbtom else 0)
```

## 3. Strom

1. **Scene → New Scene** → **Other Node** → `StaticBody2D`. Premenuj ho na `Strom`.
2. Pridaj pod neho:

| Uzol | Typ | Nastavenie |
|---|---|---|
| `Obrazok` | Sprite2D | Texture `strom.png` · Offset `0, -49` |
| `CollisionShape2D` | CollisionShape2D | RectangleShape2D, Size `12, 8` · Position `0, -4` |

3. Ulož ako `strom.tscn`. Skript netreba.

## 4. Oheň

1. Nová scéna → `StaticBody2D`, názov `Ohen`. Pridaj pod neho:

| Uzol | Typ | Nastavenie |
|---|---|---|
| `Obrazok` | Sprite2D | Texture `ohen.png` · Offset `0, -13` · Hframes `4` |
| `CollisionShape2D` | CollisionShape2D | RectangleShape2D, Size `22, 10` · Position `0, -5` |
| `Svetlo` | PointLight2D | Position `0, -10` · Color `ff9e52` · Texture `svetlo.png` · Texture Scale `1.2` |

2. Ulož ako `ohen.tscn` a pridaj skript `ohen.gd`:

```gdscript
extends StaticBody2D

var cas = 0.0


# Oheň mení obrázky a svetlo bliká.
func _process(delta):
	cas += delta
	$Obrazok.frame = int(cas * 8) % 4
	$Svetlo.energy = 0.6 + sin(cas * 9) * 0.08 + sin(cas * 23) * 0.05
```

## 5. Záhon

1. Nová scéna → `StaticBody2D`, názov `Zahon`. Pridaj pod neho:

| Uzol | Typ | Nastavenie |
|---|---|---|
| `Obrazok` | Sprite2D | Texture `zahon.png` · Offset `0, -13` · Hframes `3` |
| `CollisionShape2D` | CollisionShape2D | RectangleShape2D, Size `32, 12` · Position `0, -8` |
| `Dosah` | Area2D | |
| `CollisionShape2D` **pod** `Dosah` | CollisionShape2D | nový RectangleShape2D, Size `30, 48` · Position `0, -8` |
| `Napoveda` | Label | Horizontal Alignment `Center` · Size `100, 14` · Position `-50, -48` · Z Index `6` · Theme Overrides: Font Size `8`, Outline Size `4`, Font Outline Color `1d1628` |

   *Prvá kolízia je debna, do ktorej narazíš. Dosah je väčší a len zisťuje, či stojíš blízko. Size a Position pri texte sú v Layout → Transform.*

2. Ulož ako `zahon.tscn` a pridaj skript `zahon.gd`:

```gdscript
extends StaticBody2D

const CAS_RASTU = 8.0
const NAPOVEDY = ["E zasadiť", "rastie...", "E pozbierať"]

var faza = 0  # 0 prázdny, 1 rastie, 2 zrelý
var cas = 0.0


func _process(delta):
	# 1. Rast
	if faza == 1:
		cas += delta
		if cas > CAS_RASTU:
			faza = 2
			cas = 0

	# 2. Stojí pri mne hráč?
	$Napoveda.visible = false
	for kto in $Dosah.get_overlapping_bodies():
		if kto.name == "Hrac":
			$Napoveda.visible = true
			if Input.is_action_just_pressed("pouzi"):
				pouzi(kto)

	# 3. Obrázok a text podľa fázy
	$Obrazok.frame = faza
	$Napoveda.text = NAPOVEDY[faza]


func pouzi(hrac):
	if faza == 0 and hrac.semena > 0:
		hrac.semena -= 1
		faza = 1
	elif faza == 2:
		hrac.mrkvy += 1
		hrac.semena += randi_range(1, 2)  # z mrkvy dostaneš aj nové semená
		faza = 0
```

## 6. Batoh

1. Nová scéna → **Other Node** → `CanvasLayer`, názov `Batoh`. Poskladaj:

```
Batoh                   (CanvasLayer)
├─ Tma                  (ColorRect)
├─ Vnutro               (TextureRect)
├─ Peniaze              (TextureRect)
│  └─ Pocet             (Label)
├─ Mrkva                (TextureRect)
│  └─ Pocet             (Label)
└─ Semena               (TextureRect)
   └─ Pocet             (Label)
```

2. Nastav:

| Uzol | Nastavenie |
|---|---|
| `Batoh` | Layer `2` · Visible **vypnúť** · Process → Mode `Always` (beží, aj keď hra stojí) |
| `Tma` | Color `08060a`, priehľadnosť A `230` · Size `384, 216` |
| `Vnutro` | Texture `batoh.png` · Position `30, 0` · Size `324, 216` |
| `Peniaze` | Texture `peniaze.png` · Position `252, 32` · Size `59, 31` |
| `Mrkva` | Texture `mrkva.png` · Position `121, 122` · Size `44, 54` |
| `Semena` | Texture `semena.png` · Position `68, 126` · Size `38, 46` |
| každý `Pocet` | Horizontal Alignment `Center` · Size `60, 14` · Font Size `8`, Outline Size `4`, Font Outline Color `1d1628` |
| `Pocet` Position | pod `Peniaze` `-1, 31` · pod `Mrkva` `-8, 54` · pod `Semena` `-11, 46` |

   Všetkým štyrom TextureRect nastav najprv **Expand Mode** `Ignore Size` (inak sa nedajú zmenšiť) a **Texture → Filter** `Linear`. Kreslené veci majú byť hladké, nie pixelové.

3. Ulož ako `batoh.tscn` a pridaj skript `batoh.gd`:

```gdscript
extends CanvasLayer

@onready var hrac = $"../Hrac"


# B otvorí a zavrie batoh. Kým je otvorený, hra stojí.
func _process(_delta):
	if Input.is_action_just_pressed("batoh"):
		visible = not visible
		get_tree().paused = visible

	# Vec je v batohu vidieť, len keď ju máš.
	$Peniaze.visible = hrac.peniaze > 0
	$Mrkva.visible = hrac.mrkvy > 0
	$Semena.visible = hrac.semena > 0
	$Peniaze/Pocet.text = str(hrac.peniaze) + " $"
	$Mrkva/Pocet.text = str(hrac.mrkvy) + "x"
	$Semena/Pocet.text = str(hrac.semena) + "x"
```

## 7. Svet

1. **Scene → New Scene** → **2D Scene**, názov `Svet`. V Inspectore zapni **Ordering → Y Sort Enabled**. To je tá hĺbka.
2. Poskladaj:

```
Svet                    (Node2D)
├─ Zem                  (Sprite2D)
├─ Nalada               (CanvasModulate)
├─ Jazero               (StaticBody2D)
│  └─ CollisionShape2D
├─ Chata                (StaticBody2D)
│  ├─ Obrazok           (Sprite2D)
│  ├─ CollisionShape2D
│  └─ Svetlo            (PointLight2D)
├─ Los                  (StaticBody2D)
│  ├─ Obrazok           (Sprite2D)
│  └─ CollisionShape2D
├─ Vykup                (StaticBody2D)
│  ├─ Obrazok           (Sprite2D)
│  ├─ CollisionShape2D
│  ├─ Dosah             (Area2D)
│  │  └─ CollisionShape2D
│  ├─ Napoveda          (Label)
│  └─ Svetlo            (PointLight2D)
├─ Ohen                 (potiahni ohen.tscn)
├─ Zahon až Zahon6      (potiahni zahon.tscn, potom 5× Ctrl+D)
├─ Strom až Strom16     (potiahni strom.tscn, potom Ctrl+D)
├─ Hrac                 (potiahni hrac.tscn)
├─ Obrazovka            (CanvasLayer)
│  └─ Napis             (Label)
└─ Batoh                (potiahni batoh.tscn)
```

3. Nastav hlavné uzly:

| Uzol | Nastavenie |
|---|---|
| `Zem` | Texture `zem.png` · Centered **vypnúť** · Z Index `-1` |
| `Nalada` | Color `9ea8db` (studený podvečer) |
| `Jazero` | Position `130, 385` |
| `Chata` | Position `150, 190` |
| `Los` | Position `636, 120` |
| `Vykup` | Position `610, 360` |
| `Ohen` | Position `330, 158` |
| `Hrac` | Position `300, 220` |
| `Napis` | Position `6, 4` · Font Size `10`, Outline Size `4`, Font Outline Color `1d1628` |

4. Nastav, čo je v nich. Každá kolízia má svoj **nový** tvar:

| Uzol | Nastavenie |
|---|---|
| `Jazero` → CollisionShape2D | CapsuleShape2D, Radius `46`, Height `180` · Rotation `90` |
| `Chata` → Obrazok | Texture `chata.png` · Offset `0, -47` |
| `Chata` → CollisionShape2D | RectangleShape2D, Size `104, 36` · Position `0, -18` |
| `Chata` → Svetlo | Position `0, -14` · Color `ffc76b` · Energy `0.5` · Texture `svetlo.png` · Texture Scale `0.7` |
| `Los` → Obrazok | Texture `los.png` · Offset `0, -23` · Flip H zapnúť |
| `Los` → CollisionShape2D | RectangleShape2D, Size `40, 10` · Position `0, -5` |
| `Vykup` → Obrazok | Texture `vykup.png` · Offset `0, -30` |
| `Vykup` → CollisionShape2D | RectangleShape2D, Size `68, 20` · Position `0, -10` |
| `Vykup` → Dosah → CollisionShape2D | RectangleShape2D, Size `60, 24` · Position `0, 10` |
| `Vykup` → Napoveda | Text `E predať mrkvu (5 $)` · Horizontal Alignment `Center` · Size `160, 14` · Position `-80, -82` · Z Index `6` · Font Size `8`, Outline Size `4`, Font Outline Color `1d1628` |
| `Vykup` → Svetlo | Position `0, -20` · Color `ffc76b` · Energy `0.5` · Texture `svetlo.png` · Texture Scale `0.6` |

5. Rozmiestni záhony a stromy. Stromy môžeš dať aj inam, je to tvoj les:

   - Záhony: `440, 190` · `488, 190` · `536, 190` · `440, 246` · `488, 246` · `536, 246`
   - Stromy: `40, 120` · `262, 96` · `420, 110` · `500, 84` · `576, 120` · `690, 170` · `30, 290` · `700, 300` · `290, 330` · `330, 470` · `470, 400` · `560, 466` · `686, 440` · `230, 474` · `400, 330` · `60, 474`

6. Ulož ako `svet.tscn`. Uzlu `Vykup` pridaj skript `vykup.gd`:

```gdscript
extends StaticBody2D

const CENA_MRKVY = 5
const HLASKY = [
	"Zase mrkva? No dobre.",
	"Los sa na teba pýtal.",
	"Nemáš niečo... zelenšie?",
	"Ja som tu nikdy nebol, jasné?",
	"V zime mrkva. Podozrivé.",
]


func _ready():
	$Dosah.body_exited.connect(odisiel)


func _process(_delta):
	$Napoveda.visible = false
	for kto in $Dosah.get_overlapping_bodies():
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

7. Uzlu `Svet` pridaj skript `svet.gd`:

```gdscript
extends Node2D


func _process(_delta):
	$Obrazovka/Napis.text = str($Hrac.peniaze) + " $\nB batoh"
```

## 8. Hraj

Stlač **F5** → **Select Current** (musíš mať otvorený `svet.tscn`).

**Ovládanie:** W A S D chôdza · E zasadiť, pozbierať, predať · B batoh · F8 vypne hru

## Keď niečo nejde

| Problém | Oprava |
|---|---|
| Farmár je stále pred stromom alebo stále za ním | `Svet` → zapni **Y Sort Enabled** a skontroluj Offset obrázka |
| Vidím osem farmárov naraz | `Obrazok` → Hframes má byť `8` |
| Svet je posunutý | `Zem` → vypni **Centered** |
| Batoh sa otvorí, ale už nezavrie | `Batoh` → Process → Mode má byť `Always` |
| Veci v batohu sú obrovské | Expand Mode má byť `Ignore Size`, potom nastav Size |
| E nič nerobí | V Input Map chýba `pouzi` alebo sa hráč nevolá `Hrac` |
| `Node not found` | Uzol sa volá inak ako v zozname |

## Skús sám

Toto je najdôležitejšia časť. Zmeň, spusti, pozri sa, čo sa stalo:

1. V `zahon.gd` zmeň `CAS_RASTU` na `0.5`.
2. Uzlu `Nalada` daj farbu `4a5290`. Je noc a oheň zrazu vyzerá úplne inak.
3. Do `HLASKY` vo `vykup.gd` pridaj vlastnú hlášku. Nezabudni na úvodzovky a čiarku.
4. V `ohen.gd` zmeň `0.08` na `0.4`.
5. Nakresli si vlastný strom a daj ho do `strom.tscn` namiesto môjho.

**Deň 2:** noc, drzý los, vlci, ploty a pasce.
