# Deň 1: postava, ktorá chodí a zrúti krabice

Na konci dňa budeš mať toto. Všetko naklikáš sám.

![Výsledok](obrazky/naraz.jpg)

V priečinku `hotovo/` je celý projekt. Keď sa zasekneš, otvor ho v Godote a porovnaj so svojím.

**Potrebuješ:** Godot 4.7 (verzia *Standard*) z https://godotengine.org/download/linux. Na Linuxe sa neinštaluje: zip rozbaľ, súboru povoľ spustenie (pravý klik → Vlastnosti → Povolenia) a otvor ho.

## 3 slová, ktoré treba vedieť

| Slovo | Čo to je |
|---|---|
| **Uzol** (node) | Jedna vec v hre: svetlo, tvar, kamera |
| **Scéna** (scene) | Viac uzlov spolu, uložených v súbore: napríklad postava alebo krabica |
| **Skript** (script) | Text, ktorý hovorí uzlu, čo má robiť |

V editore je vľavo **Scene** (zoznam uzlov) a vpravo **Inspector** (nastavenia vybraného uzla). Uzol pridáš tlačidlom **+** alebo `Ctrl+A`, premenuješ ho cez `F2`.

## 1. Nový projekt

1. **Create** → názov `Moja hra` → Renderer **Compatibility** (ide aj na slabšom PC) → **Create**.

## 2. Svet

1. Vľavo klikni **3D Scene**. Uzol premenuj na `Svet`.
2. Hore nad 3D oknom klikni na **⋮** vedľa ikon slnka a zemegule. Daj **Add Sun to Scene**, potom znova **⋮** → **Add Environment to Scene**.
3. Vyber `DirectionalLight3D` a v Inspectore nastav **Light → Energy** na `0.7`.
4. Vyber `Svet`, pridaj uzol **CSGBox3D** a premenuj ho na `Zem`. V Inspectore:
   - **Size**: `40`, `1`, `40`
   - **Use Collision**: zapnúť (inak cez zem prepadneš)
   - **Material** → New StandardMaterial3D → klikni naň → **Albedo → Color** `4d8c41`
   - **Transform → Position** Y: `-0.5`
5. `Ctrl+S`, ulož ako `svet.tscn`.

## 3. Krabica

1. **Scene → New Scene** → **Other Node** → `RigidBody3D`. Premenuj ho na `Krabica`.
   *RigidBody3D = vec, ktorú hýbe fyzika: padá, kotúľa sa, dá sa tlačiť.*
2. V Inspectore nastav **Mass** `2`.
3. Pod `Krabica` pridaj **MeshInstance3D** → **Mesh** → New BoxMesh → klikni naň → **Material** → New StandardMaterial3D → farba `a06933`.
   *Mesh = to, čo vidíš.*
4. Pod `Krabica` pridaj **CollisionShape3D** → **Shape** → New BoxShape3D.
   *Collision = to, do čoho sa dá naraziť.*
5. Ulož ako `krabica.tscn`.

## 4. Postava

1. **Scene → New Scene** → **Other Node** → `CharacterBody3D`. Premenuj ho na `Hrac`.
2. Poskladaj pod ním presne toto. Na názvoch záleží, skript ich hľadá:

```
Hrac                  (CharacterBody3D)
├─ CollisionShape3D
├─ Telo               (Node3D)
│  ├─ Trup            (MeshInstance3D)
│  ├─ OkoL            (MeshInstance3D)
│  └─ OkoP            (MeshInstance3D)
└─ Rameno             (SpringArm3D)
   └─ Camera3D
```

3. Nastav v Inspectore:

| Uzol | Nastavenie | Position |
|---|---|---|
| `CollisionShape3D` | Shape: CapsuleShape3D, Radius `0.4`, Height `1.6` | `0, 0.8, 0` |
| `Trup` | Mesh: CapsuleMesh, Radius `0.4`, Height `1.6`, farba `2a5dcc` | `0, 0.8, 0` |
| `OkoL` | Mesh: SphereMesh, Radius `0.12`, Height `0.24`, farba biela | `-0.15, 1.2, -0.35` |
| `OkoP` | to isté ako `OkoL` (stačí `Ctrl+D`) | `0.15, 1.2, -0.35` |
| `Rameno` | Spring Length `5`, Rotation X `-20` | `0, 1.5, 0` |

   *Rameno drží kameru 5 metrov za postavou a pri stene ju pritiahne bližšie.*

4. Ulož ako `hrac.tscn`.

## 5. Klávesy

**Project → Project Settings → Input Map**. Hore napíš názov, daj **Add**, potom **+** pri ňom a stlač kláves:

| Názov | Kláves |
|---|---|
| `dopredu` | W |
| `dozadu` | S |
| `vlavo` | A |
| `vpravo` | D |

Názvy píš bez dĺžňov, presne takto. Medzerník a Esc už Godot pozná.

## 6. Skript

Klikni na `Hrac`, vľavo hore na ikonu **zvitku s pluskom** (Attach Script), názov `hrac.gd`, **Create**. Zmaž, čo tam je, a vlož toto:

```gdscript
extends CharacterBody3D

# Tieto čísla môžeš meniť a skúšať, čo to spraví.
const RYCHLOST = 5.0
const SKOK = 5.0
const SILA_TLACENIA = 2.2
const CITLIVOST_MYSI = 0.003

@onready var telo = $Telo
@onready var rameno = $Rameno

var cas = 0.0


# Spustí sa raz, keď hra začne.
func _ready():
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	rameno.add_excluded_object(get_rid())


# Spustí sa pri každom pohybe myši alebo stlačení klávesu.
func _unhandled_input(event):
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		rameno.rotation.y -= event.relative.x * CITLIVOST_MYSI
		rameno.rotation.x -= event.relative.y * CITLIVOST_MYSI
		rameno.rotation.x = clamp(rameno.rotation.x, -1.2, 0.2)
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

	# 2. Chôdza tam, kam sa pozerá kamera
	var klavesy = Input.get_vector("vlavo", "vpravo", "dopredu", "dozadu")
	var smer = Vector3(klavesy.x, 0, klavesy.y).rotated(Vector3.UP, rameno.rotation.y)
	velocity.x = smer.x * RYCHLOST
	velocity.z = smer.z * RYCHLOST

	# 3. Telo sa otočí do smeru chôdze a kolíše sa
	if smer != Vector3.ZERO:
		cas += delta
		telo.rotation.y = lerp_angle(telo.rotation.y, atan2(-smer.x, -smer.z), 10 * delta)
		telo.rotation.z = sin(cas * 12) * 0.12
	else:
		telo.rotation.z = lerp(telo.rotation.z, 0.0, 10 * delta)

	move_and_slide()

	# 4. Tlačenie krabíc
	for i in get_slide_collision_count():
		var naraz = get_slide_collision(i)
		if naraz.get_collider() is RigidBody3D:
			naraz.get_collider().apply_central_impulse(-naraz.get_normal() * SILA_TLACENIA)
```

`Ctrl+S`.

## 7. Spoj to a hraj

1. Otvor `svet.tscn`. Zo spodného panela **FileSystem** potiahni myšou do sveta `hrac.tscn` a nastav mu Position `0, 0, 0`.
2. Potiahni tam `krabica.tscn`, potom ju 5-krát skopíruj cez `Ctrl+D`. Pyramída má tieto pozície:
   - dole: `-1.2, 0.5, -5` · `0, 0.5, -5` · `1.2, 0.5, -5`
   - v strede: `-0.6, 1.5, -5` · `0.6, 1.5, -5`
   - hore: `0, 2.5, -5`
3. Stlač **F5** → **Select Current**.

**Ovládanie:** WASD chôdza · myš kamera · medzerník skok · Esc uvoľní myš · F8 vypne hru

## Keď niečo nejde

| Problém | Oprava |
|---|---|
| Prepadnem cez zem | `Zem` → zapni **Use Collision** |
| `The InputMap action "dopredu" doesn't exist` | Preklep v názve v Input Map |
| `Node not found: "Telo"` | Uzol sa volá inak ako v zozname v kroku 4 |
| Oči sú vzadu | Pozícia Z očí má byť mínus: `-0.35` |

## Skús sám

Toto je najdôležitejšia časť. Zmeň, spusti, pozri sa, čo sa stalo:

1. V skripte zmeň `SKOK` na `12`.
2. `SILA_TLACENIA` daj na `10` a vbehni do krabíc.
3. Pri kolísaní zmeň `0.12` na `0.5`. Tak vyzerá poriadne nešikovná postava.
4. Zmeň farbu postavy a postav vlastnú vežu z krabíc.

![Postava](obrazky/postava.jpg)

**Deň 2:** zdvihneš krabicu, ponesieš ju a hodíš.
