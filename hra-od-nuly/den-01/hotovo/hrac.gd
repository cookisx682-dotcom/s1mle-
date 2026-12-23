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
