# ETDEL © 2026 — environnement : vent et rafales, courant et marée, état de mer (agent environnement)
"""Environnement du monde simulé (§ 5.7, § 5.8).

J1b : `EnvironnementUniforme` (vent et courant uniformes réglés par les postes, § 11.1). Champs de courant, marée
et rafales : J7.
"""

from pytheas.serveur.environnement.uniforme import EnvironnementUniforme

__all__ = ["EnvironnementUniforme"]
