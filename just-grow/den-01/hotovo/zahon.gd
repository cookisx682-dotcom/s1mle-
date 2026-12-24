extends StaticBody2D

const CAS_RASTU = 8.0
const NAPOVEDY = ["E zasadiť", "rastie...", "E pozbierať"]

var faza = 0  # 0 prázdny, 1 rastie, 2 zrelý
var cas = 0.0


func _process(delta):
	# 1. Rast
	if faza == 1:
		cas += delta
		if cas > CAS_RASTU:
			faza = 2
			cas = 0

	# 2. Stojí pri mne hráč?
	$Napoveda.visible = false
	for kto in $Dosah.get_overlapping_bodies():
		if kto.name == "Hrac":
			$Napoveda.visible = true
			if Input.is_action_just_pressed("pouzi"):
				pouzi(kto)

	# 3. Obrázok a text podľa fázy
	$Obrazok.frame = faza
	$Napoveda.text = NAPOVEDY[faza]


func pouzi(hrac):
	if faza == 0 and hrac.semena > 0:
		hrac.semena -= 1
		faza = 1
	elif faza == 2:
		hrac.mrkvy += 1
		hrac.semena += randi_range(1, 2)  # z mrkvy dostaneš aj nové semená
		faza = 0
