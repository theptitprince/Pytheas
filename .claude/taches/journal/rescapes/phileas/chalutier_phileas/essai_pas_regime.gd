extends SceneTree

func _init() -> void:
	for e: Array in [[-170.0, 213.0], [-660.0, 831.0], [-25.0, 80.0], [-100.0, 100.0], [-68.7, 76.3], [-110.7, 123.0], [-192.8, 241.0], [-134.7, 177.7], [-912.0, 1203.0]]:
		print(e, " -> ", Unites.pas_etiquette_regime(e[0], e[1]))
	quit()
