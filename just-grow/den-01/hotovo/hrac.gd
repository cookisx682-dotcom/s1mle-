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
