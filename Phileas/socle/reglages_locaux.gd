# ETDEL © 2026 — réglages locaux de l'utilisateur (user://) : écriture permise ou coupée pour toute la fenêtre
#
# J6a : une fenêtre lancée pour une vérification (--capture) ou avec --sans-reglages lit les réglages gardés de
# l'utilisateur (touches, échelle du texte, panneaux, pupitre) mais n'en écrit aucun : elle ne change rien de ce que
# l'utilisateur a réglé. Chaque script qui enregistre un réglage dans user:// consulte ecriture_permise() avant.
extends RefCounted

## Faux : aucun réglage n'est écrit dans user:// par cette fenêtre.
static var ecriture := true


static func ecriture_permise() -> bool:
	return ecriture
