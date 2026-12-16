# ETDEL © 2026 — outil hors jeu : contrôle du point de vue « timonerie » de chaque navire joué (officier derrière le pupitre)
#
#   godot --headless --path phileas --script res://outils/verifier_point_timonerie.gd [-- --navire <nom>]
#
# Navires décrits comme le serveur les publie (Python du dépôt voisin), avec leur timonerie et leur pupitre. Vérifie que
# les yeux par défaut sont derrière le pupitre, dans la timonerie, et à HAUTEUR_YEUX du plancher (docs/40_navires.md
# § 8.6). Une ligne par navire : recul, et plus proche point de mer vu dans l'axe par-dessus l'appui des vitres et le
# pupitre (sans la coque), en avant de l'étrave, contre la limite de SOLAS V/22 ; bornes du recul réglable au poste. Code de sortie : 0 si tout passe, 1 sinon.
extends SceneTree

const Coherence := preload("res://tests/coherence_navires3d.gd")
const ModeleTiers := preload("res://navires3d/modele_tiers.gd")
const Timonerie := preload("res://poste/vue3d/timonerie.gd")
const PostesVue := preload("res://socle/postes_vue.gd")


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var seul := args[args.find("--navire") + 1] if args.has("--navire") else ""
	var navires := Coherence._descriptions()
	var echecs := 0 if not navires.is_empty() else 1
	for nom: String in navires:
		if not seul.is_empty() and nom != seul:
			continue
		var modele := ModeleTiers.construire_navire(navires[nom][0], 0, navires[nom][1], {"interieur": true})
		var interieur := Timonerie.new(modele.timonerie)
		modele.add_child(interieur.racine)
		var p := modele.passerelle
		var recul := interieur.recul_debout(p.x)
		var oeil := PostesVue.position_poste(p, PostesVue.TIMONERIE, Vector2(NAN, NAN), recul)
		var pupitre := interieur.x_arriere_pupitre()
		var limites := interieur.limites_recul(p.x)      # recul réglable au poste
		var conforme: bool = oeil.x <= pupitre - Timonerie.MARGE_DEBOUT + 1e-3 \
				and oeil.x >= float(modele.timonerie["x_arriere"]) + Timonerie.MARGE_DEBOUT \
				and limites.x <= 0.0 and recul <= limites.y + 1e-3 and limites.y <= PostesVue.RECUL_ARRIERE \
				and absf(oeil.z - float(modele.timonerie["plancher"]) - PostesVue.HAUTEUR_YEUX) < 0.06
		var pente := _pente(interieur, modele.timonerie, oeil)
		var etrave := 0.5 * p.L_OA
		print("%s %s : recul %.2f m (bord du pupitre %+.2f m, fond %.1f m, yeux de la fiche à 0), réglable de %+.2f à %+.2f m ; mer vue à partir de %.0f m de l'étrave (site %.1f°), limite %.0f m" % [
				"ok  " if conforme else "ÉCHEC", nom, recul, pupitre - p.x, float(modele.timonerie["x_arriere"]) - p.x,
				limites.x - recul, limites.y - recul,
				oeil.z / pente - (etrave - oeil.x), -rad_to_deg(atan(pente)), minf(2.0 * p.L_OA, 500.0)])
		echecs += 0 if conforme else 1
		modele.free()
	print("verifier_point_timonerie : %s" % ["conforme" if echecs == 0 else "ECHEC (%d)" % echecs])
	quit(0 if echecs == 0 else 1)


## Pente vers le bas (tangente) du rayon le plus bas, dans l'axe, qui passe l'appui des vitres et le pupitre.
static func _pente(interieur: Timonerie, cotes: Dictionary, oeil: Vector3) -> float:
	var pente := (oeil.z - float(cotes["allege"])) / (float(cotes["x_avant"]) - oeil.x)
	for piece: Array in PostesVue.pieces_visibles(interieur.racine):
		for q: Vector3 in (piece[1] as Transform3D) * (piece[0] as MeshInstance3D).mesh.get_faces():
			var avance := -q.z - oeil.x
			if absf(q.x) <= Timonerie.DEMI_CORPS and avance > 0.05 and q.y < oeil.z:
				pente = minf(pente, (oeil.z - q.y) / avance)
	return pente
