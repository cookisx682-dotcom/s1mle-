extends Area2D

# Ako hlboko každá ryba žije (od, do) a ako rýchlo pláva.
const RYBY = {
	"ostriez": {"od": 210, "do": 340, "rychlost": 30},
	"pstruh": {"od": 340, "do": 520, "rychlost": 55},
	"sumec": {"od": 540, "do": 670, "rychlost": 20},
}

var druh = ""
var smer = 1
var cas = 0.0


# Pri vzniku si náhodne vyberie druh, miesto a smer.
func _ready():
	druh = RYBY.keys().pick_random()
	$Obrazok.texture = load("res://obrazky/" + druh + ".png")
	position = Vector2(randf_range(150, 800), randf_range(RYBY[druh]["od"], RYBY[druh]["do"]))
	smer = [-1, 1].pick_random()
	cas = randf_range(0, 10)
	body_entered.connect(dotyk)


func _physics_process(delta):
	cas += delta
	position.x += smer * RYBY[druh]["rychlost"] * delta
	position.y += sin(cas * 2) * 6 * delta
	if position.x < 140:
		smer = 1
	if position.x > 810:
		smer = -1
	$Obrazok.flip_h = smer < 0
	$Obrazok.frame = int(cas * 5) % 2


func dotyk(kto):
	if kto.has_method("chyt") and kto.chyt(druh):
		queue_free()
