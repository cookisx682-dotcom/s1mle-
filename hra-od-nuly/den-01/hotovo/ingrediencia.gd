extends Area2D

const RYCHLOST = 70.0
const DRUHY = ["paradajka", "syr", "chlieb", "salat"]

var druh = ""


# Pri vzniku si náhodne vyberie, čím bude.
func _ready():
	druh = DRUHY.pick_random()
	$Sprite2D.texture = load("res://obrazky/" + druh + ".png")
	body_entered.connect(dotyk)


func _physics_process(delta):
	position.y += RYCHLOST * delta
	if position.y > 146:
		queue_free()  # dopadla na zem, zmizne


func dotyk(kto):
	if kto.has_method("chyt") and kto.chyt(druh):
		queue_free()
