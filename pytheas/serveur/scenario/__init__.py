# ETDEL © 2026 — scénarios : exercice au départ (J1b) ; déclencheurs, actions, pannes à venir (agent scénarios)
"""Moteur de scénario (§ 10.1).

Un scénario (`bibliotheque/scenarios/<nom>.toml`, format décrit et lu par `pytheas.commun.bibliotheque`) fixe la
zone, la graine des générateurs aléatoires (§ 4.8), l'accélération et la pause initiales, et chaque navire au
départ : modèle de la bibliothèque, position, cap vrai, vitesse en route droite établie, barre et régime (0.5.0 :
régime de chaque ligne d'arbres nommée et ordre de chaque propulseur latéral ; 0.6.0 : pas de chaque ligne à pas
variable, lignes en drapeau, barre donnée à chaque safran nommé).

J1b : `charger_exercice` (exercice.py) en fait un `Exercice` prêt à tourner : zone chargée, navires à leur état
initial dans le monde, ordres initiaux déposés pour le pas 0, et ce que le serveur publie aux postes (message
« navires »). Déclencheurs, actions et pannes en cours d'exercice viennent avec la station instructeur
(à partir de J6).
"""

from pytheas.serveur.scenario.exercice import Exercice, NavireExercice, charger_exercice

__all__ = ["Exercice", "NavireExercice", "charger_exercice"]
