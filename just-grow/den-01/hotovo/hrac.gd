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
