# ETDEL © 2026 — scénarios : exercice au départ (agent scénarios)
"""Moteur de scénario (§ 10.1).

Un scénario est une situation de départ, sans mission : aucun objectif, score, texte de mission ni déclencheur
programmé ; l'instructeur agit en direct (§ 10.2). Le fichier (`enregistrements/scenarios/<nom>.toml`, format lu
par `pytheas.commun.bibliotheque`) fixe la zone, la graine des générateurs aléatoires (§ 4.8), le début,
l'environnement et chaque navire au départ : modèle, position, cap vrai, vitesse, régimes ou pas, propulseurs,
instruments en service, cabine, livrée, route.

`charger_exercice` (exercice.py) en fait un `Exercice` prêt à tourner : zone chargée, navires à leur état initial
dans le monde, ordres initiaux déposés pour le pas 0, et ce que le serveur publie aux postes (message « navires »).
"""

from pytheas.serveur.scenario.exercice import Exercice, NavireExercice, charger_exercice

__all__ = ["Exercice", "NavireExercice", "charger_exercice"]
