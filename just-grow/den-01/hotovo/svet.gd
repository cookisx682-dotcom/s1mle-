extends Node2D


func _process(_delta):
	$Obrazovka/Napis.text = str($Hrac.peniaze) + " $\nB batoh"
