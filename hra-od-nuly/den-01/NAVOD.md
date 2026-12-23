# Deň 1: kuchár chytá, čo padá z neba

Hra z prvej osoby: z neba padajú ingrediencie, chytáš ich do košíka. Miesta je málo. Keď je plno, vrátiš sa do kuchyne a varíš z toho, čo máš.

Dnes spravíš prvú časť: svet, chôdzu, pozeranie myšou, padanie a chytanie.

![Výsledok](obrazky/hra.png)

V priečinku `hotovo/` je celý projekt. Keď sa zasekneš, otvor ho v Godote a porovnaj so svojím.

**Potrebuješ:**
- Godot 4.7 (*Standard*) z https://godotengine.org/download/linux. Neinštaluje sa: zip rozbaľ, súboru povoľ spustenie (pravý klik → Vlastnosti → Povolenia) a otvor ho.
- 3D modely: stiahni [modely.zip](modely.zip) a rozbaľ.

## 3 slová, ktoré treba vedieť

| Slovo | Čo to je |
|---|---|
| **Uzol** (node) | Jedna vec v hre: svetlo, kamera, model |
| **Scéna** (scene) | Viac uzlov spolu v jednom súbore: napríklad hráč |
| **Skript** (script) | Text, ktorý hovorí uzlu, čo má robiť |

Vľavo je **Scene** (zoznam uzlov), vpravo **Inspector** (nastavenia vybraného uzla), dole vľavo **FileSystem** (súbory). Uzol pridáš cez **+** alebo `Ctrl+A`, premenuješ cez `F2`.

## 1. Projekt a klávesy

1. **Create** → názov `Kuchar` → Renderer **Compatibility** → **Create**.
2. Rozbalený priečinok `modely` potiahni myšou do **FileSystem**.
3. **Project → Project Settings → Display → Window**: Viewport Width `1280`, Height `720`, Stretch → Mode `canvas_items`.
4. V tom istom okne otvor **Input Map**. Hore napíš názov, daj **Add**, potom **+** pri ňom a stlač kláves:

| Názov | Kláves |
|---|---|
| `dopredu` | W |
| `dozadu` | S |
| `vlavo` | A |
| `vpravo` | D |

Názvy píš bez dĺžňov, presne takto.

## 2. Hráč

1. **Scene → New Scene** → **Other Node** → `CharacterBody3D`. Premenuj ho na `Hrac`.
2. Poskladaj pod ním toto. Na názvoch záleží, skript ich hľadá:

```
Hrac                    (CharacterBody3D)
├─ CollisionShape3D
└─ Kamera               (Camera3D)
   └─ ruky              (potiahni ruky.glb z FileSystem na Kameru)
```

3. Nastav v Inspectore:

| Uzol | Nastavenie | Position |
|---|---|---|
| `CollisionShape3D` | Shape: CapsuleShape3D, Radius `0.4`, Height `1.8` | `0, 0.9, 0` |
| `Kamera` | | `0, 1.6, 0` (výška očí) |
| `ruky` | | `0, 0, 0` |

   *CollisionShape = tvoje telo, čím narážaš a chytáš. Ruky sú pod kamerou, takže sa hýbu s pohľadom.*

4. Ulož (`Ctrl+S`) ako `hrac.tscn`.
5. Klikni na `Hrac`, potom na ikonu **zvitku s pluskom** (Attach Script), názov `hrac.gd`, **Create**. Zmaž, čo tam je, a vlož:

```gdscript
extends CharacterBody3D

# Tieto čísla môžeš meniť a skúšať, čo to spraví.
const RYCHLOST = 6.0
const SKOK = 5.0
const CITLIVOST_MYSI = 0.003
const MIESTA_V_BATOHU = 5

var batoh = []


# Spustí sa raz, keď hra začne. Schová myš.
func _ready():
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


# Spustí sa pri pohybe myši alebo stlačení klávesu.
func _unhandled_input(event):
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		rotation.y -= event.relative.x * CITLIVOST_MYSI  # doľava a doprava sa točí celý kuchár
		$Kamera.rotation.x -= event.relative.y * CITLIVOST_MYSI  # hore a dole len hlava
		$Kamera.rotation.x = clamp($Kamera.rotation.x, -1.4, 1.4)
	if event.is_action_pressed("ui_cancel"):
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	if event is InputEventMouseButton and event.pressed:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


# Spúšťa sa 60-krát za sekundu.
func _physics_process(delta):
	# 1. Gravitácia a skok
	if not is_on_floor():
		velocity += get_gravity() * delta
	elif Input.is_action_just_pressed("ui_accept"):
		velocity.y = SKOK

	# 2. Chôdza tam, kam sa pozerám
	var klavesy = Input.get_vector("vlavo", "vpravo", "dopredu", "dozadu")
	var smer = transform.basis * Vector3(klavesy.x, 0, klavesy.y)
	velocity.x = smer.x * RYCHLOST
	velocity.z = smer.z * RYCHLOST

	move_and_slide()

	# 3. Aby som nespadol z okraja sveta
	position.x = clamp(position.x, -14, 14)
	position.z = clamp(position.z, -14, 14)


# Toto zavolá ingrediencia, keď sa ma dotkne.
func chyt(co):
	if batoh.size() < MIESTA_V_BATOHU:
		batoh.append(co)
		return true
	return false
```

## 3. Ingrediencia

1. **Scene → New Scene** → **Other Node** → `Area3D`. Premenuj ju na `Ingrediencia`.
   *Area3D = oblasť, ktorá zistí, že sa jej niekto dotkol.*
2. Pridaj pod ňu **CollisionShape3D** → **Shape** → New SphereShape3D → **Radius** `0.6`.
3. Pridaj pod ňu **MeshInstance3D** a premenuj ho na `Znacka`. **Mesh** → New CylinderMesh → klikni naň:
   - Top Radius `0.4`, Bottom Radius `0.4`, Height `0.02`
   - **Material** → New StandardMaterial3D → **Albedo → Color** `ffd23f`

   *To je žltý kruh na zemi, ktorý ukazuje, kam jedlo padne. Samotné jedlo pridá skript.*
4. Ulož ako `ingrediencia.tscn` a pridaj jej skript `ingrediencia.gd`:

```gdscript
extends Area3D

const RYCHLOST = 3.0
const DRUHY = ["paradajka", "syr", "chlieb", "salat"]

var druh = ""


# Pri vzniku si náhodne vyberie, čím bude.
func _ready():
	druh = DRUHY.pick_random()
	add_child(load("res://modely/" + druh + ".glb").instantiate())
	body_entered.connect(dotyk)


func _physics_process(delta):
	position.y -= RYCHLOST * delta
	rotation.y += 2 * delta  # pomaly sa točí
	$Znacka.global_position.y = 0.03  # žltý kruh ostáva na zemi, ukazuje, kam to padne
	if position.y < 0.4:
		queue_free()  # dopadla na zem, zmizne


func dotyk(kto):
	if kto.has_method("chyt") and kto.chyt(druh):
		queue_free()
```

## 4. Svet

1. **Scene → New Scene** → **3D Scene**. Premenuj uzol na `Svet`.
2. Hore nad 3D oknom klikni na **⋮** vedľa ikon slnka a zemegule: **Add Sun to Scene**, potom znova **⋮** → **Add Environment to Scene**.
3. Poskladaj zvyšok:

```
Svet                       (Node3D)
├─ DirectionalLight3D      (už tam je)
├─ WorldEnvironment        (už tam je)
├─ Zem                     (CSGBox3D)
├─ Kuchyna                 (StaticBody3D)
│  ├─ kuchyna              (potiahni kuchyna.glb)
│  └─ CollisionShape3D
├─ plot                    (potiahni plot.glb)
├─ Hrac                    (potiahni hrac.tscn)
├─ Casovac                 (Timer)
└─ Obrazovka               (CanvasLayer)
   └─ Napis                (Label)
```

4. Nastav v Inspectore:

| Uzol | Nastavenie |
|---|---|
| `DirectionalLight3D` | Light → Energy `0.8` · Rotation `-50, 30, 0` · Shadow → Enabled |
| `WorldEnvironment` | klikni na Environment: Ambient Light → Source `Color`, Color `fff5e6`, Energy `0.4` · Tonemap → Mode `Linear` · Glow vypnúť |
| `Zem` | Size `30, 1, 30` · Position `0, -0.5, 0` · **Use Collision** zapnúť · Material → New StandardMaterial3D, farba `4d8c41` |
| `Kuchyna` | Position `0, 0, -12` |
| `CollisionShape3D` pod `Kuchyna` | Shape: BoxShape3D, Size `6, 4, 4` · Position `0, 2, 0` |
| `kuchyna`, `plot`, `Hrac` | Position `0, 0, 0` |
| `Casovac` | Wait Time `1` · **Autostart** zapnúť |
| `Napis` | Layout → Transform → Position `24, 16` · Theme Overrides → Font Sizes → `40` |

5. Z FileSystem poťahaj do sveta `strom.glb`, koľko chceš a kam chceš. Toto je tvoj svet.
6. Ulož ako `svet.tscn` a uzlu `Svet` pridaj skript `svet.gd`:

```gdscript
extends Node3D

const INGREDIENCIA = preload("res://ingrediencia.tscn")


func _ready():
	$Casovac.timeout.connect(nova_ingrediencia)


# Napíše, koľko je v batohu.
func _process(_delta):
	var pocet = $Hrac.batoh.size()
	$Obrazovka/Napis.text = "Batoh: " + str(pocet) + " / " + str($Hrac.MIESTA_V_BATOHU)
	if pocet == $Hrac.MIESTA_V_BATOHU:
		$Obrazovka/Napis.text += "  PLNÝ!"


# Časovač toto zavolá každú sekundu.
func nova_ingrediencia():
	var nova = INGREDIENCIA.instantiate()
	nova.position = Vector3(randf_range(-7, 7), 12, randf_range(-7, 7))
	add_child(nova)
```

## 5. Hraj

Stlač **F5** → **Select Current** (musíš mať otvorený `svet.tscn`).

**Ovládanie:** WASD chôdza · myš pohľad · medzerník skok · Esc uvoľní myš · F8 vypne hru

Postav sa na žltý kruh a jedlo spadne do košíka.

## Keď niečo nejde

| Problém | Oprava |
|---|---|
| Prepadnem cez zem | `Zem` → zapni **Use Collision** |
| Prejdem cez kuchyňu | `Kuchyna` nemá CollisionShape3D |
| `The InputMap action "dopredu" doesn't exist` | Preklep v názve v Input Map |
| Nič nepadá | `Casovac` → zapni **Autostart** |
| `Node not found` | Uzol sa volá inak ako v zozname |

## Skús sám

Toto je najdôležitejšia časť. Zmeň, spusti, pozri sa, čo sa stalo:

1. V `hrac.gd` zmeň `SKOK` na `12`.
2. `MIESTA_V_BATOHU` daj na `10`.
3. V Inspectore zmeň `Casovac` → Wait Time na `0.2`. Bude pršať jedlo.
4. V `ingrediencia.gd` zmeň `RYCHLOST` na `8`. Dá sa to ešte chytiť?
5. Pridaj vlastné jedlo: stiahni model `.glb`, ulož ho do `modely` ako `vajce.glb` a do `DRUHY` pridaj `"vajce"`.

**Deň 2:** bomby, životy a návrat do kuchyne s plným batohom.
**Deň 3:** varenie z toho, čo máš v batohu.
