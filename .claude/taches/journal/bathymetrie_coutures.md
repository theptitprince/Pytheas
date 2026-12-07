<!-- ETDEL © 2026 — journal : bathymétrie du moteur aux coutures des rectangles (part A, 27/11/2026) -->
# Bathymétrie du moteur aux coutures (lecture seule)

Monde mesuré : `Pytheas\monde\manche` (version 4bf48600e5cc), chargé par `zone._bathymetrie_pyramide`. Scripts : scratchpad de la session (`coutures.py`, `sources.py`, `checks.py`, `diff270.py`).

## Règle effective (code lu)
- La marge du MNT n'est écrite que par `donnees_moteur.produire` (ancien découpage, `bathy/<zone>.bin`). Le monde en pyramide prend ses fonds de `outils\monde_3d\grilles.py` :
  - maître pris dans son contour seulement (l. 120-129) ;
  - base en mosaïque de 25 m : une maille va à la fenêtre qui contient son centre ; hors de toute fenêtre seulement, à la première fenêtre dont le rectangle la couvre ; deux fenêtres qui se chevauchent arrêtent la production (l. 136-203) ;
  - une tuile ne garde que les mailles dont le centre est dans son contour : partition par niveau.
- Pytheas (`pytheas/commun/bathymetrie.py`) : une maille donnée deux fois au même niveau fait refuser le chargement (l. 517) ; en un point, le niveau le plus fin dont les quatre nœuds sont finis répond (l. 556-571) ; hors de tout niveau, `cote_hors_monde` = 110,73 m ZH (`zone.py` l. 719-722).

## Mesures
- Base au pas de 25 m : 80 884 963 mailles finies, dont 0 hors de toute fenêtre.
- (a) Le Havre / base : dans le contour, 498 248 mailles sur 498 248 égales au bit près au MNT maître. Dans le rectangle hors contour, la tuile est la base, pas la marge (écart à la marge : 3,94 m en moyenne, 24,39 m au plus). Sauts : 0,01 à 0,05 m à la bascule 10/5 m ; 0,08 à 1,30 m sur le bord Ouest du contour ; 2,6 m au plus sur le bord Nord (terre, falaises).
- (c) Hastings / Beachy Head : saut au plus de 0,11 m sur cinq profils de 2,5 km. Seul point discriminant : (608 788, 611 112). La fenêtre Hastings donne −3,28 m NM, la marge de Beachy +3,26 m ; le moteur rend −3,29 m NM, la fenêtre.
- (b) Opale / Douvres : couture absente. `base_douvres` n'est pas livrée : la tuile 9/257/171 manque à l'index (vérifié). À Kingsdown, à l'ouest de 1,40625° E, le moteur rend 110,73 m ZH (hors du monde), contre −0,8 à 3 m ZH côté Opale, soit un saut de 63 à 97 m. C'est la côte du Kent rendue en eau profonde.

## Conclusion
- **Défaut de marge à la place d'une fenêtre : non**, par construction et par mesure.
- **Défaut voisin : le bord du monde à 1,40625° E.** À corriger chez Monde en livrant `base_douvres` (9/257/171). Côté Pytheas, `cote_hors_monde` reste à fixer (§ 7.12.5).
- **Monde livré périmé à Newhaven** : 270 mailles de la fenêtre Hastings (9/256/171) s'écartent jusqu'à 9,40 m de son MNT, refait le 26/11 à 20 h 37 (chenal de Newhaven), après les tuiles (26/11, 7 h 26). Il faut relivrer.
- **Non mesuré** : les agrégats de 50 et 200 m (`base_agr`), lus par la carte seule, peuvent moyenner des mailles de marge au bord d'une tuile.

## Références
Documents utilisés : `pytheas/commun/bathymetrie.py`, `pytheas/commun/zone.py`, `outils/monde_3d/grilles.py` et `donnees_moteur.py` (Monde), `docs/30_monde.md` § 7.5 et § 7.12.
Documents utiles : `docs/10_physique.md` § 5.9.
