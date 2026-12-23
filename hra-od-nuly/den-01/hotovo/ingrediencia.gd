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
