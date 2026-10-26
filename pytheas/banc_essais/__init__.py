# ETDEL © 2026 — banc d'essais : manœuvres scriptées et rapports (agent validation)
"""Banc d'essais (§ 5.13) : manœuvres scriptées sans affichage, grandeurs OMI, comparaison aux références.

- `grandeurs`   : avance, transfert, diamètre tactique, giration initiale, dépassements (fonctions pures) ;
- `manoeuvres`  : point d'autopropulsion, giration, zig-zag, coût d'un pas (navire vu comme une boîte noire) ;
- `references`  : valeurs calculées publiées du KVLCC2 (annexe A) et critères OMI MSC.137(76) ;
- `campagne`    : enchaînement des essais J1 d'un navire et tableau de conformité ;
- `rapport`     : tableau texte, rapport Markdown, graphiques matplotlib.

Lancement : python -m pytheas.banc_essais --navire kvlcc2 [kvlcc2_l7] [--rapport] [--tracer]
"""
