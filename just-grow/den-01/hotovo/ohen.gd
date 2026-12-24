extends StaticBody2D

var cas = 0.0


# Oheň mení obrázky a svetlo bliká.
func _process(delta):
	cas += delta
	$Obrazok.frame = int(cas * 8) % 4
	$Svetlo.energy = 0.6 + sin(cas * 9) * 0.08 + sin(cas * 23) * 0.05
