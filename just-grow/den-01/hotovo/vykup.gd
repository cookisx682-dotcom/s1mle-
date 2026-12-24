extends StaticBody2D

const CENA_MRKVY = 5
const HLASKY = [
	"Zase mrkva? No dobre.",
	"Los sa na teba pýtal.",
	"Nemáš niečo... zelenšie?",
	"Ja som tu nikdy nebol, jasné?",
	"V zime mrkva. Podozrivé.",
]


func _ready():
	$Dosah.body_exited.connect(odisiel)


func _process(_delta):
	$Napoveda.visible = false
	for kto in $Dosah.get_overlapping_bodies():
		if kto.name == "Hrac":
			$Napoveda.visible = true
			if Input.is_action_just_pressed("pouzi"):
				predaj(kto)


# Predá všetko naraz a predavač niečo povie.
func predaj(hrac):
	if hrac.mrkvy == 0:
		$Napoveda.text = "S prázdnymi rukami? Choď preč."
		return
	hrac.peniaze += hrac.mrkvy * CENA_MRKVY
	hrac.mrkvy = 0
	$Napoveda.text = HLASKY.pick_random()


# Keď hráč odíde, text sa vráti na začiatok.
func odisiel(_kto):
	$Napoveda.text = "E predať mrkvu (5 $)"
