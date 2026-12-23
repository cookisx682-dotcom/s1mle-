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
