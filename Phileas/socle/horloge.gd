# ETDEL © 2026 — heure de simulation du serveur : référence horaire du poste, de ses appareils et de ses instruments
#
# Une seule heure de simulation, celle du serveur (docs/00_cadre.md § 4.4). Le client réseau la pose à chaque état
# accepté ; tout ce qui se compte en temps simulé la lit ici : distances, âges, cadences, historiques, temporisations.
# Elle est figée en pause, va plus vite en accéléré et repart de 0 à chaque exercice. L'horloge du PC
# (Time.get_ticks_msec) ne sert qu'à l'interface (clignotement, appui long, attente d'une publication) et au réseau
# (délais, relances).
extends RefCounted

## s de simulation du dernier état accepté.
static var heure := 0.0


## La même en millisecondes entières (dates de réception du lecteur NMEA).
static func ms() -> int:
	return roundi(heure * 1000.0)
