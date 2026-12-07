extends SceneTree
func _init() -> void:
	var ok := true
	for c in [[1.0, "▲ "], [-1.0, "▼ "], [0.0, ""], [0.02, ""], [-0.02, ""], [NAN, ""]]:
		var r: String = Unites.fleche_longitudinale(c[0])
		print(c[0], " -> '", r, "' ", "OK" if r == c[1] else "ECHEC")
		ok = ok and r == c[1]
	var e := Protocole.EtatNavire.new()
	print("u_eau sans mesure: ", e.u_eau())
	e.mesures = {"loch": {"u_eau": -1.4}}
	ok = ok and is_equal_approx(e.u_eau(), -1.4)
	var v := Protocole.EtatNavire.new()          # flux vérité (ETAT), navire culant : mesures vide
	v.u = -1.4
	v.vitesse_surface = 1.4
	print("verite : fond '", Unites.fleche_longitudinale(v.u), "' surface '", Unites.fleche_longitudinale(v.u_eau()), "'")
	ok = ok and Unites.fleche_longitudinale(v.u) == "▼ " and Unites.fleche_longitudinale(v.u_eau()) == ""
	v.u_eau_verite = -1.4                        # champ u_eau de l'état vérité : surface ▼ aussi
	print("verite avec u_eau : surface '", Unites.fleche_longitudinale(v.u_eau()), "'")
	ok = ok and Unites.fleche_longitudinale(v.u_eau()) == "▼ "
	e.u_eau_verite = 2.0
	ok = ok and is_equal_approx(e.u_eau(), -1.4)   # le loch prime sur la vérité
	var f := SystemFont.new()
	print("glyphes ▲▼ : ", f.has_char(0x25B2), f.has_char(0x25BC))
	print("RESULTAT ", "OK" if ok else "ECHEC")
	quit(0 if ok else 1)
