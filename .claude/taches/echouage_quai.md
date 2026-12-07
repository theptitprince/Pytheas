Échouage le long d'un quai sur une zone du monde — résumé de l'étude (session principale, 15/11/2026) et tâche à venir. **Rien n'est codé : la correction touche la physique (règle 1) et attend la décision d'ETDEL** (deux questions en fin de fichier).

## Défaut (ETDEL, accostage à Port 2000, 15/11/2026)
« NAVIRE FIGÉ — échouage (fond de 6.4 m) », E-Flexer à 49°27,548' N 000°09,239' E, cap 282,6°, session `Pytheas\enregistrements\sessions\2026-11-15_180755_port_2000_eflexer_maquette` (figeage au pas 76 933, vitesse latérale 0,110 m/s vers le quai, flanc tribord à 1,90 m du trait SLCONS « Quai du Havre »). La grille des fonds (5 m) est juste (19,89 m d'eau à mi-marée jusqu'au pied du quai) ; `BathymetrieGrille.cotes` interpole en bilinéaire entre la maille de quai (+5,05 m NM) et sa voisine en eau (−19,89 m) : le mur devient une rampe sur une maille. Les cinq points de carène lisent 20,89 / 19,89 / 19,89 / 19,89 / 6,41 m.

## Mesures
- Hauteur d'eau lue à 0 / 1 / 2 / 3 / 4 / 5 m du trait : 0 / 1,69 / 6,59 / 11,49 / 16,39 / 19,89 m ; avec la correction : 19,89 m dès 0,5 m.
- Quais en eau profonde où l'eau fait moins de 6,4 m à 2,1 m du trait : 13,2 % des points à Port 2000, 25,6 % au Havre (le cas d'ETDEL est le plus défavorable, selon l'endroit où le trait tombe dans la maille).
- Faussés aussi le long d'un quai : petits fonds (h/T 2,744 au lieu de 3,139 : environ 6,5 % de raideur en embardée et en lacet en trop), berge en marche (Y de Norrbin +22 %, N +37 %), hauteur sous quille publiée et alerte, contrôle de la position de départ (départ à quai refusé à tort), trafic (navire figé à moins de 2 à 3 m d'un quai). Non faussés : sondeur (sur l'axe), carte des postes, ECDIS, alerte « à terre ».

## Correction proposée (étape 1, principal : `pytheas/commun/bathymetrie.py`, deux lignes de `zone.py`)
Dans `BathymetrieGrille.cotes`, zone du monde seulement (`cote_terre = zh − pm95`, None ailleurs) : dans un carré qui mêle des mailles au-dessus de la PM95 et des mailles en eau, un point du côté de l'eau est interpolé sur les seules mailles en eau (poids bilinéaires renormalisés), et l'on garde le plus profond de cette valeur et de la valeur brute. Le critère de terre est celui du contrat pour « à terre » : aucun seuil nouveau.
- Le fond n'est jamais rendu moins profond ; « à terre » ne change jamais (0 changement sur 400 000 points) ; la valeur ne change que sur 0,77 % (Port 2000), 0,96 % (Le Havre), 0,14 % (`essai_monde`) de la surface ; la hauteur d'eau reste continue en eau et ne saute qu'à la limite de la terre.
- Plage en pente douce : inchangée (il faut au moins 53° de pente à mi-marée pour 6,4 m de tirant d'eau pour que le résultat change). Talus de chenal : inchangé (mailles en eau). Enrochements et digues : deviennent verticaux eux aussi (le MNT maître ne porte pas leur talus) : 799 et 378 carrés sur 5 591 à Port 2000.
- Zone `essai` (bathymétrie paramétrique) : intacte ; banc identique au bit près attendu. Sessions anciennes en port sur un monde : divergent (admis, § 4.8).
- Écartées : maille la plus proche (escalier à ±2,3 m du trait, le navire d'ETDEL serait à terre) ; seuil sur l'eau du moment (sauts avec la marée) ; seuil de pente (valeur inventée).

## Contact au quai (étape 2, principal pour `zone.py`, hydro pour `contact.py`)
Après l'étape 1 seule, le mur est l'isoligne PM95 de la grille : derrière le trait mesuré de 2,45 m en médiane à Port 2000 (95 % : 4,3 m), 2,1 m au Havre ; un navire qui pousse entre de 0 à 4 m dans le quai avant « échouage, fond de 0,0 m ». Faces de quai : polylignes SLCONS CATSLC 6 de la cellule la plus fine (26 à Port 2000, 13,5 km ; 6 au Havre, 1,6 km ; arêtes mesurées à moins d'un mètre) en `Ouvrage(genre="quai")`. Blocage dans `contact.py` : la normale se choisit par `a_terre` à ±0,25 m du milieu du segment, ce qui échoue sur 134 des 138 segments à Port 2000 : repli par vote de la polyligne à ±(pas de la grille). Valeurs existantes (rien d'inventé) : quai nu, pénalité de période 4 s, ζ = 0,3, μ = 0,3, figeage au-delà de 0,05 m/s de vitesse normale (`V_SEUIL_OUVRAGE`, ESTIME) ; aucune défense livrée (ni position ni saillie).

## Essais (validation, écrits depuis le document, sans lire le code)
E-Flexer à 0,5 / 1 / 2,1 m d'un quai vertical synthétique : pas d'échouage ; à 0,2 m derrière l'isoligne : figé « fond de 0,0 m » ; plage à 1:50 et 1:5 : cotes et lieu d'échouage identiques au bit près ; continuité en eau ; fond jamais moins profond ; état du pas 76 933 : hauteur sous quille d'au moins 13 m. Banc complet et `tests/banc/test_empreintes.py` identiques ; rejeu au bit près d'un accostage neuf.

## Décision d'ETDEL (15/11/2026)
« oui, corrige, sur tous les quais qui existent sur toutes les cartes » : la correction du fond est faite, et les faces de quai sont tirées de toutes les cellules de toutes les zones. La vitesse de figeage d'un quai nu reste la valeur existante (0,05 m/s), sans réponse de sa part ; défenses et talus des enrochements à demander à Monde.

## Questions à ETDEL (physique)
1. Une maille au-dessus de la PM95 cesse-t-elle de relever le fond de l'eau voisine (mur vertical là où la grille dit « à terre » : quais, mais aussi digues et enrochements) ? Défaut proposé : oui, sans talus ajouté ; demander à Monde s'il porte le talus des enrochements.
2. Faute de défenses livrées, un quai du monde est-il un ouvrage nu (se présenter à moins de 0,05 m/s de vitesse normale, sinon figé ; l'abordage du 15/11 à 0,11 m/s le serait) ? Défaut proposé : oui avec la valeur existante ; demander les défenses à Monde (§ 7.12.5).

## À savoir
`charger_zone` sur une zone du monde écrit les rendus de carte dans `monde\<zone>\carte\rendu_s57\` (dérivés, hors git) : une étude « en lecture seule » qui charge une zone écrit donc dans son dossier.

## Références
- Documents utilisés : `docs/10_physique.md` § 5.8 ; `docs/30_monde.md` § 7.12, § 7.16 ; `pytheas/commun/bathymetrie.py`, `zone.py`, `pytheas/serveur/contacts.py`, `physique/contact.py`, `petits_fonds.py`, `berge.py`.
- Documents utiles : `docs/00_cadre.md` § 4.8 ; `.claude/taches/monde_compose_plan.md`.
