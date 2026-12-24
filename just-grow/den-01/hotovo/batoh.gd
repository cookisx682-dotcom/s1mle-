extends CanvasLayer

@onready var hrac = $"../Hrac"


# B otvorí a zavrie batoh. Kým je otvorený, hra stojí.
func _process(_delta):
	if Input.is_action_just_pressed("batoh"):
		visible = not visible
		get_tree().paused = visible

	# Vec je v batohu vidieť, len keď ju máš.
	$Peniaze.visible = hrac.peniaze > 0
	$Mrkva.visible = hrac.mrkvy > 0
	$Semena.visible = hrac.semena > 0
	$Peniaze/Pocet.text = str(hrac.peniaze) + " $"
	$Mrkva/Pocet.text = str(hrac.mrkvy) + "x"
	$Semena/Pocet.text = str(hrac.semena) + "x"
