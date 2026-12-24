extends Node2D

const RYBA = preload("res://ryba.tscn")
const POCET_RYB = 16

var v_chate = 0


func _ready():
	for i in POCET_RYB:
		add_child(RYBA.instantiate())


func _process(_delta):
	# 1. Pri diere vyložíš ryby do chaty a do jazera priplávajú nové
	if $Hrac.pri_diere() and $Hrac.sietka.size() > 0:
		for i in $Hrac.sietka.size():
			add_child(RYBA.instantiate())
		v_chate += $Hrac.sietka.size()
		$Hrac.sietka.clear()

	# 2. Čím hlbšie, tým väčšia tma
	var hlbka = clamp(($Hrac.position.y - 200) / 450, 0, 1)
	$Tma.color = Color.WHITE.lerp(Color(0.45, 0.5, 0.7), hlbka)
	$Hrac/Svetlo.energy = hlbka * 1.3

	# 3. Nápisy a pásik tepla
	$Obrazovka/Teplo.size.x = $Hrac.teplo
	$Obrazovka/Napis.text = "Sieťka: " + str($Hrac.sietka.size()) + " / " + str($Hrac.MIESTA_V_SIETKE) + "\nV chate: " + str(v_chate)
