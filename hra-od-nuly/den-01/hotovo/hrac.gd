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
