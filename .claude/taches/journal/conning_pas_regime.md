# Conning : pas d'étiquette de la jauge de régime
Défaut : étiquettes tous les 50 tr/min illisibles sur le chalutier 20 m (−660/831 tr/min).
Correctif : `Unites.pas_etiquette_regime(min, max)` (socle/unites.gd), employée par `conning.gd` l. 183 (jauge générale et lignes d'arbres) ; suite 10, 20, 50, 100, 200, 500, 1000, au plus 10 intervalles ; graduation à la moitié.
Écart à la consigne : régime max ≤ 120 tr/min garde 10 (sinon le KVLCC2, 145 tr/min d'étendue, passait à 20).
Avant/après (min/max → pas) : KVLCC2 −68,7/76,3 : 10 → 10 ; porte-conteneurs ≤ 104 : 10 → 10 ; Blandine −110,7/123 : 50 → 50 ; ferries −134,7/177,7 : 50 → 50 ; chalutiers −170/213, −193/241 : 50 → 50 ; chalutier 20 m en −660/831 : 50 → 200.
Autre jauge de régime avec pas fixe : aucune (les autres `regler` du conning sont barre, giration, air, pas −100/100 en %, ou reçoivent le pas de `_construire_lignes`).
Contrôle : tests/essai_pas_regime.gd (ignoré par git), --check-only de unites.gd et conning.gd : 0 erreur. Rien commité.

Références : poste/conning.gd, socle/unites.gd, Pytheas/navires/*/navire.toml.
