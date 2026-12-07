# ETDEL © 2026 — essai : cotes du gabarit « peche » au-dessus de la flottaison (ignoré par git)
extends SceneTree

const Protocole := preload("res://reseau/protocole.gd")
const N3D := preload("res://navires3d/navire_3d.gd")
var G = load("res://navires3d/gabarits.gd")
const Coque := preload("res://navires3d/coque.gd")
const A_FONCTION := "pavois_peche"

func _init() -> void:
	var sortie := []
	var py := "D:/CLAUDE_CODE/_SIMU/Pytheas/.venv/Scripts/python.exe"
	OS.set_environment("PYTHONPATH", "D:/CLAUDE_CODE/_SIMU/Pytheas")
	OS.execute(py, ["-c", "from pytheas.banc_essais.fiches import imprimer_navires_vues; imprimer_navires_vues()"], sortie, true)
	var texte := "\n".join(sortie)
	var ligne := texte.substr(texte.find("NAVIRES_JSON:") + 13).split("\n")[0]
	var msg: Dictionary = JSON.parse_string(ligne)
	var app := {}
	for n: Dictionary in msg["navires"]:
		app[n["nom"]] = n.get("apparence", {})
		n.erase("apparence")
	var navs := Protocole.lire_navires(msg, Protocole.Lecteur.new())
	for d in navs.liste:
		if not d.nom.begins_with("peche_chalutier"):
			continue
		var p := N3D.passerelle_de(d, app.get(d.nom, {}))
		var k: Coque = Coque.new(G.forme(N3D.gabarit_de(d, app.get(d.nom, {})), d, p))
		var hw := 1.1
		var hs := 1.1
		if G.get_script_method_list().any(func(m): return m["name"] == A_FONCTION):
			var h: Vector2 = G.pavois_peche(p, k)
			hw = h.x
			hs = h.y
		var m = N3D.construire(d, 0, app.get(d.nom, {}), {})
		print("CONSTRUIT ", d.nom, " ", m != null)
		var xg: float = k.gaillard["x"]
		print("== %s  gabarit=%s  oeil_fiche=%.2f  gaillard_x=%.2f" % [d.nom, N3D.gabarit_de(d, app.get(d.nom, {})), p.hauteur_oeil, xg])
		print("pont: arriere %.2f  milieu %.2f  x_tim %.2f  x=8 %.2f  etrave %.2f" % [k.hauteur_pont(k.x_ar + 0.5), k.hauteur_pont(0.0), k.hauteur_pont(p.x), k.hauteur_pont(8.0), k.hauteur_pont(k.x_av - 0.1)])
		print("pavois h travail %.2f shelter %.2f ; haut: arriere %.2f  milieu %.2f  avant(etrave) %.2f" % [hw, hs, k.hauteur_pont(k.x_ar + 0.5) + hw, k.hauteur_pont(0.0) + (hs if 0.0 > xg else hw), k.hauteur_pont(k.x_av - 0.1) + hs])
		var pl := p.hauteur_oeil - 1.7
		print("timonerie: plancher %.2f (pont dessous %.2f) oeil %.2f ; marge oeil - haut pavois etrave = %.2f" % [pl, k.hauteur_pont(p.x), p.hauteur_oeil, p.hauteur_oeil - (k.hauteur_pont(k.x_av - 0.1) + hs)])
		for nom in ["avant", "arriere"]:
			var x: float = p.get("plage_%s_x" % nom)
			var h: float = p.get("plage_%s_hauteur" % nom)
			if is_nan(h):
				continue
			var pont: float = k.hauteur_pont(x)
			var pav: float = pont + (hs if x > xg else hw)
			print("plage %s x=%.1f: plancher %.2f pont dessous %.2f oeil %.2f  haut pavois local %.2f marge %.2f" % [nom, x, h - 1.7, pont, h, pav, h - pav])
	quit()
