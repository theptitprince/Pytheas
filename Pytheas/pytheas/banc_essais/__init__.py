# ETDEL © 2026 — banc d'essais : manœuvres scriptées et rapports (agent validation)
"""Banc d'essais (§ 5.13) : manœuvres scriptées sans affichage, grandeurs OMI, comparaison aux références.

- `grandeurs`   : avance, transfert, diamètre tactique, giration initiale, dépassements (fonctions pures) ;
- `manoeuvres`  : point d'autopropulsion, giration, zig-zag, coût d'un pas (navire vu comme une boîte noire) ;
- `references`  : valeurs calculées publiées du KVLCC2 (annexe A) et du ferry bi-hélice de 100 m d'Okuda et al.
                  (2019S, 2021), critères OMI MSC.137(76) ;
- `bihelice`    : contrôles des navires à deux lignes d'arbres et à propulseur latéral (étape bi-hélice, 0.5.0) ;
- `pas_variable`: navires à hélices à pas variable (puissance, vitesse, une ligne en drapeau, sonde de la série B,
                  étape « ferry classe E-Flexer », 0.6.0) ;
- `propulseurs` : plusieurs propulseurs latéraux (efforts au repos, efficacité en route, évitage sur place, 0.6.0) ;
- `empreintes`  : empreintes au bit près des campagnes (non-régression des navires validés) ;
- `campagne`    : enchaînement des essais J1 d'un navire et tableau de conformité ;
- `rapport`     : tableau texte, rapport Markdown, graphiques matplotlib.

Lancement : python -m pytheas.banc_essais --navire kvlcc2 [kvlcc2_l7] [ferry_hiroshima_maquette] [ferry_cote_d_opale]
[ferry_hiroshima] [--rapport] [--tracer]
"""
