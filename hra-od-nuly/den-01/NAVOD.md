# Deň 1: kuchár chytá, čo padá z neba

Hra: z neba padajú ingrediencie, kuchár ich chytá do malého batoha. Keď je plný, vráti sa do kuchyne a varí z toho, čo má.

Dnes spravíš prvú časť: chôdzu, skok, padanie a batoh.

![Výsledok](obrazky/hra.png)

V priečinku `hotovo/` je celý projekt. Keď sa zasekneš, otvor ho v Godote a porovnaj so svojím.

**Potrebuješ:**
- Godot 4.7 (*Standard*) z https://godotengine.org/download/linux. Neinštaluje sa: zip rozbaľ, súboru povoľ spustenie (pravý klik → Vlastnosti → Povolenia) a otvor ho.
- Obrázky: stiahni [obrazky-do-hry.zip](obrazky-do-hry.zip) a rozbaľ.

## 3 slová, ktoré treba vedieť

| Slovo | Čo to je |
|---|---|
| **Uzol** (node) | Jedna vec v hre: obrázok, text, časovač |
| **Scéna** (scene) | Viac uzlov spolu v jednom súbore: napríklad kuchár |
| **Skript** (script) | Text, ktorý hovorí uzlu, čo má robiť |

Vľavo je **Scene** (zoznam uzlov), vpravo **Inspector** (nastavenia vybraného uzla), dole vľavo **FileSystem** (súbory). Uzol pridáš cez **+** alebo `Ctrl+A`, premenuješ cez `F2`.

## 1. Projekt

1. **Create** → názov `Kuchar` → Renderer **Compatibility** → **Create**.
2. Rozbalený priečinok `obrazky` potiahni myšou do **FileSystem**.
3. **Project → Project Settings**, zapni **Advanced Settings** a nastav:

| Kde | Nastavenie | Hodnota |
|---|---|---|
| Display → Window | Viewport Width / Height | `320` / `180` |
| Display → Window | Window Width / Height Override | `1280` / `720` |
| Display → Window | Stretch → Mode | `canvas_items` |
| Rendering → Textures | Default Texture Filter | `Nearest` |

*Hra je maličká (320×180) a zväčší sa 4-krát. `Nearest` znamená, že pixely ostanú ostré.*

## 2. Kuchár

1. **Scene → New Scene** → **Other Node** → `CharacterBody2D`. Premenuj ho na `Hrac`.
2. Pridaj pod neho **Sprite2D**. Do **Texture** potiahni `kuchar.png` a v časti **Animation** nastav **Hframes** `2`.
   *V obrázku sú dva kroky vedľa seba, Hframes ho rozdelí na polovice.*
3. Pod `Hrac` pridaj **CollisionShape2D** → **Shape** → New RectangleShape2D → klikni naň → **Size** `12`, `24`.
   *Collision = to, čím sa dá naraziť a chytať.*
4. Ulož (`Ctrl+S`) ako `hrac.tscn`.
5. Klikni na `Hrac`, potom na ikonu **zvitku s pluskom** (Attach Script), názov `hrac.gd`, **Create**. Zmaž, čo tam je, a vlož:

```gdscript
extends CharacterBody2D

# Tieto čísla môžeš meniť a skúšať, čo to spraví.
const RYCHLOST = 120.0
const SKOK = 230.0
const MIESTA_V_BATOHU = 5

var batoh = []
var cas = 0.0


# Spúšťa sa 60-krát za sekundu.
func _physics_process(delta):
	# 1. Gravitácia a skok
	if not is_on_floor():
		velocity += get_gravity() * delta
	elif Input.is_action_just_pressed("ui_accept"):
		velocity.y = -SKOK

	# 2. Chôdza: šípka vľavo je -1, vpravo 1, nič je 0
	var smer = Input.get_axis("ui_left", "ui_right")
	velocity.x = smer * RYCHLOST

	# 3. Otočenie obrázka a krok
	if smer != 0:
		$Sprite2D.flip_h = smer < 0
		cas += delta
		$Sprite2D.frame = int(cas * 8) % 2
	else:
		$Sprite2D.frame = 0

	move_and_slide()
	position.x = clamp(position.x, 8, 312)


# Toto zavolá ingrediencia, keď sa kuchára dotkne.
func chyt(co):
	if batoh.size() < MIESTA_V_BATOHU:
		batoh.append(co)
		return true
	return false
```

## 3. Ingrediencia

1. **Scene → New Scene** → **Other Node** → `Area2D`. Premenuj ju na `Ingrediencia`.
   *Area2D = oblasť, ktorá zistí, že sa jej niekto dotkol.*
2. Pridaj pod ňu **Sprite2D** a do **Texture** potiahni `paradajka.png`.
3. Pridaj pod ňu **CollisionShape2D** → **Shape** → New CircleShape2D → **Radius** `6`.
4. Ulož ako `ingrediencia.tscn` a pridaj jej skript `ingrediencia.gd`:

```gdscript
extends Area2D

const RYCHLOST = 70.0
const DRUHY = ["paradajka", "syr", "chlieb", "salat"]

var druh = ""


# Pri vzniku si náhodne vyberie, čím bude.
func _ready():
	druh = DRUHY.pick_random()
	$Sprite2D.texture = load("res://obrazky/" + druh + ".png")
	body_entered.connect(dotyk)


func _physics_process(delta):
	position.y += RYCHLOST * delta
	if position.y > 146:
		queue_free()  # dopadla na zem, zmizne


func dotyk(kto):
	if kto.has_method("chyt") and kto.chyt(druh):
		queue_free()
```

## 4. Svet

1. **Scene → New Scene** → **2D Scene**. Premenuj uzol na `Svet`.
2. Poskladaj toto. Na názvoch záleží, skript ich hľadá:

```
Svet                    (Node2D)
├─ Pozadie              (Sprite2D)
├─ Zem                  (StaticBody2D)
│  └─ CollisionShape2D
├─ Hrac                 (potiahni sem hrac.tscn z FileSystem)
├─ Casovac              (Timer)
└─ Napis                (Label)
```

3. Nastav v Inspectore:

| Uzol | Nastavenie |
|---|---|
| `Pozadie` | Texture `pozadie.png`, Position `160, 90` |
| `Zem` | Position `160, 165` |
| `CollisionShape2D` pod `Zem` | Shape: RectangleShape2D, Size `320, 30` |
| `Hrac` | Position `160, 130` |
| `Casovac` | Wait Time `1`, **Autostart** zapnúť |
| `Napis` | Layout → Transform → Position `6, 4` · Theme Overrides → Font Sizes → `10` |

4. Ulož ako `svet.tscn` a uzlu `Svet` pridaj skript `svet.gd`:

```gdscript
extends Node2D

const INGREDIENCIA = preload("res://ingrediencia.tscn")


func _ready():
	$Casovac.timeout.connect(nova_ingrediencia)


# Napíše, koľko je v batohu.
func _process(_delta):
	var pocet = $Hrac.batoh.size()
	$Napis.text = "Batoh: " + str(pocet) + " / " + str($Hrac.MIESTA_V_BATOHU)
	if pocet == $Hrac.MIESTA_V_BATOHU:
		$Napis.text += "  PLNÝ!"


# Časovač toto zavolá každú sekundu.
func nova_ingrediencia():
	var nova = INGREDIENCIA.instantiate()
	nova.position = Vector2(randf_range(75, 310), -10)
	add_child(nova)
```

## 5. Hraj

Stlač **F5** → **Select Current** (musíš mať otvorený `svet.tscn`).

**Ovládanie:** šípky chôdza · medzerník skok · F8 vypne hru

## Keď niečo nejde

| Problém | Oprava |
|---|---|
| Kuchár prepadne cez zem | `Zem` nemá CollisionShape2D alebo má zlú Size |
| Vidím dvoch kuchárov naraz | Sprite2D → Hframes má byť `2` |
| Všetko je rozmazané | Default Texture Filter → `Nearest` |
| Nič nepadá | `Casovac` → zapni **Autostart** |
| `Node not found` | Uzol sa volá inak ako v zozname v kroku 4 |

## Skús sám

Toto je najdôležitejšia časť. Zmeň, spusti, pozri sa, čo sa stalo:

1. V `hrac.gd` zmeň `SKOK` na `400`.
2. `MIESTA_V_BATOHU` daj na `10`.
3. V Inspectore zmeň `Casovac` → Wait Time na `0.2`. Bude pršať jedlo.
4. Nakresli vlastnú ingredienciu 12×12 pixelov (zadarmo na piskelapp.com), ulož ju do `obrazky` ako `vajce.png` a v `ingrediencia.gd` pridaj do `DRUHY` slovo `"vajce"`.

**Deň 2:** bomby, životy a návrat do kuchyne s plným batohom.
**Deň 3:** varenie z toho, čo máš v batohu.
