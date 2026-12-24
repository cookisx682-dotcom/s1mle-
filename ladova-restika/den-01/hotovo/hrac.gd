extends CharacterBody2D

# Tieto čísla môžeš meniť a skúšať, čo to spraví.
const RYCHLOST = 110.0
const MIESTA_V_SIETKE = 4
const CHLADNUTIE = 3.0
const DIERA = Vector2(520, 178)

var sietka = []
var teplo = 100.0
var cas = 0.0


# Spúšťa sa 60-krát za sekundu.
func _physics_process(delta):
	# 1. Plávanie: lerp znamená "pomaly sa priblíž", preto to vo vode kĺže
	var smer = Input.get_vector("vlavo", "vpravo", "hore", "dole")
	velocity = velocity.lerp(smer * RYCHLOST, 3 * delta)
	move_and_slide()

	# 2. Hranice jazera
	position.x = clamp(position.x, 20, 940)
	position.y = clamp(position.y, 178, 690)

	# 3. Obrázok: otočenie a kopanie nohami
	if smer.x != 0:
		$Obrazok.flip_h = smer.x < 0
	cas += delta * (8 if smer != Vector2.ZERO else 2)
	$Obrazok.frame = int(cas) % 2

	# 4. Teplo: čím hlbšie, tým rýchlejšie mrzneš
	if pri_diere():
		teplo = min(teplo + 50 * delta, 100)
	else:
		var hlbka = (position.y - 170) / 520
		teplo -= CHLADNUTIE * (1 + hlbka) * delta
	if teplo <= 0:
		zamrzol()


func pri_diere():
	return position.distance_to(DIERA) < 35


# Vytiahnu ťa na ľad, ale o ryby v sieťke prídeš.
func zamrzol():
	sietka.clear()
	teplo = 100
	position = DIERA
	velocity = Vector2.ZERO


# Toto zavolá ryba, keď sa jej dotkneš.
func chyt(druh):
	if sietka.size() < MIESTA_V_SIETKE:
		sietka.append(druh)
		return true
	return false
