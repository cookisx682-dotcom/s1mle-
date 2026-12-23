extends Node3D

const INGREDIENCIA = preload("res://ingrediencia.tscn")


func _ready():
	$Casovac.timeout.connect(nova_ingrediencia)


# Napíše, koľko je v batohu.
func _process(_delta):
	var pocet = $Hrac.batoh.size()
	$Obrazovka/Napis.text = "Batoh: " + str(pocet) + " / " + str($Hrac.MIESTA_V_BATOHU)
	if pocet == $Hrac.MIESTA_V_BATOHU:
		$Obrazovka/Napis.text += "  PLNÝ!"


# Časovač toto zavolá každú sekundu.
func nova_ingrediencia():
	var nova = INGREDIENCIA.instantiate()
	nova.position = Vector3(randf_range(-7, 7), 12, randf_range(-7, 7))
	add_child(nova)
