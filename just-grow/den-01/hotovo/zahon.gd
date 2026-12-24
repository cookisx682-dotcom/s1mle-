extends Area2D

const CENA_SEMENA = 2
const CAS_RASTU = 4.0
const NAPOVEDY = ["E zasadiť (2 $)", "rastie...", "rastie...", "E pozbierať"]

var faza = 0  # 0 prázdny, 1 klíčok, 2 rastie, 3 zrelý
var cas = 0.0


func _process(delta):
	# 1. Rast: po 4 sekundách ďalšia fáza
	if faza == 1 or faza == 2:
		cas += delta
		if cas > CAS_RASTU:
			faza += 1
			cas = 0

	# 2. Stojí pri mne hráč?
	$Napoveda.visible = false
	for kto in get_overlapping_bodies():
		if kto.name == "Hrac":
			$Napoveda.visible = true
			if Input.is_action_just_pressed("pouzi"):
				pouzi(kto)

	# 3. Obrázok a text podľa fázy
	$Obrazok.frame = faza
	$Napoveda.text = NAPOVEDY[faza]


func pouzi(hrac):
	if faza == 0 and hrac.peniaze >= CENA_SEMENA:
		hrac.peniaze -= CENA_SEMENA
		faza = 1
	elif faza == 3:
		hrac.mrkvy += 1
		faza = 0
