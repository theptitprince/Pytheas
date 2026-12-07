Rapport hydro_conformite (agent hydro, 11/11/2026)

**Sources lues.** Taimuri et al. (2020), Ocean Engineering 218:108103, PDF ouvert d'Aalto (acris.aalto.fi), lu en entier puis effacé. Le tableau 7 et l'éq. 26 donnent les formules de Kijima, d'Ankudinov et d'Amin & Hasegawa **sans aucun domaine publié**. Recherches sans résultat pour les domaines de Kijima et al. (1990, 13 maquettes, MARSIM 90) et d'Amin & Hasegawa (2010, JASNAOE) : les originaux sont inaccessibles. Toutes les bornes sont donc `# ESTIME`.

**Bornes appliquées** (`petits_fonds.py`, `*_DOMAINE`). Méthode : étendue des carènes de commerce conventionnelles (L/B de 5 à 8) des fiches MMG, KVLCC2 et ferry d'Hiroshima validés compris, arrondie vers l'extérieur. Le paramètre de forme est tenu à la borne :
- T/Lpp dans [0,03 ; 0,07] (N′_r de Kijima) ;
- C_b·B/T dans [2,0 ; 2,7] (Y′_v de Kijima) ;
- C_b·L/T dans [11 ; 21] (sillage) ;
- C_b·L/B dans [3,0 ; 6,5] (succion).

Ankudinov n'est pas borné, faute de défaut constaté.

**Fichiers modifiés.**
- `pytheas/serveur/physique/petits_fonds.py` : bornes ci-dessus (`borner`). Facteur de 1 − t_P divisé par sa valeur à T/H = 0, (1 + p/250), pour un effet nul en eau profonde (ESTIME, aucun coefficient retouché). En-tête mis à jour.
- `pytheas/serveur/contacts.py` : une défense fige le navire à ½·k·δ² > E_nom (k borné), et non plus à δ > δ_nom. Docstring corrigée.
- `pytheas/serveur/physique/contact.py` : docstring seulement (même critère).
- `tests/hydro/test_petits_fonds.py` : 4 marques d'échec attendu retirées (succion en eau profonde ; Y′_v et N′_r ; succion ; sillage), ainsi que la fonction `hors_domaine`, devenue sans usage.
- `tests/hydro/test_figeage.py` : 1 marque retirée (critère en énergie).

**Vérification.**
- `pytest tests/hydro tests/noyau -q -m "not lent"` : 938 passés, 2 échecs attendus, 2 échecs dans `tests/noyau/test_protocole.py` (`STATUTS_AIS` absent de `protocole.gd`, hors de mon périmètre et sans lien avec cette tâche).
- Banc `--complet`, avant (copie de l'arbre avec mes fichiers à HEAD) et après, sur kvlcc2, ferry_eflexer, les trois chalutiers et conteneurs_elance : **en eau profonde, toutes les valeurs sont identiques** ; aucun verdict ne change (KVLCC2 82 conformes et 0 non conforme ; E-Flexer 81 conformes et 2 non conformes déjà présents avant, survitesse et course du pas, propulsion).
- KVLCC2 en petits fonds (normalisation de la succion seule) :
  - D_T/L bâbord 3,78 → 3,79 à h/T 1,5 et 7,09 → 7,10 à 1,2 ; tribord 6,54 → 6,55 à 1,2 ;
  - zig-zag 20°/5° à h/T 1,2 : 1er dépassement 2,23° → 2,22° (tribord d'abord), 2,36° → 2,35° (bâbord d'abord) ;
  - régime à h/T 1,2 : 37,31 → 37,27 tr/min ;
  - passage de l'E-Flexer vers la Basse de la Rade : sonde 8,02 → 8,04 m.
- Facteurs des navires de commerce : seule la succion change, de moins de 0,3 %.
- Giration en petits fonds des fiches (`fiches.calculer_petits_fonds`), D_T/L à h/T 2 ; 1,5 ; 1,2 (« — » : aucune route établie) :

| Navire | Avant | Après |
|---|---|---|
| chalutier 16 m | 0,67 ; — ; — | 2,81 ; 3,21 ; 5,02 |
| chalutier 20 m | 0,94 ; 0,58 ; — | 2,73 ; 3,10 ; 4,88 |
| chalutier USE | 1,72 ; 0,93 ; 0,66 | 3,22 ; 3,67 ; 5,76 |
| conteneurs_elance | 4,13 ; 3,45 ; — | 4,38 ; 4,59 ; 4,37 |

  Une route est maintenant établie partout, et le diamètre croît quand le fond diminue, comme attendu. Seul l'élancé n'est pas monotone à 1,2 (vitesse établie tombée à 10,2 nœuds).

**Ce qui reste.**
- `test_contact.py::…a_l_ecrasement_nominal…[peche_chalutier]` reste en échec attendu : ce test exige que les seuils en écrasement et en énergie coïncident, ce que la raideur bornée empêche. Le figeage suit maintenant le critère en énergie du § ; ce test est à revoir par l'agent principal.
- **À l'agent principal (docs/, que je ne modifie pas) :**
  - § 5.9 dit « borné au domaine publié (Taimuri et al. 2020) », mais Taimuri ne publie aucun domaine : la consigne est à reformuler (bornes ESTIME ci-dessus) ;
  - le facteur de 1 − t_P est rapporté à sa valeur à T/H = 0 : à écrire au § 5.9 et dans la note `recherches/j5_petits_fonds_squat.md` (tableau, ligne 66) ;
  - § 5.13 « Petits fonds des chalutiers et de l'élancé » : routes établies et diamètres croissants désormais, à mettre à jour ;
  - résistance de Lackenby (E5-5) inchangée.

**Doutes.**
- Les bornes reposent sur l'étendue de notre bibliothèque, pas sur les bases de données des régressions. Un vrai domaine publié les remplacerait.
- Le facteur de Y′_v de l'élancé augmente (2,05 → 3,36 à h/T 1,2), car son C_b·B/T de 1,48 est tenu à 2,0.
- Les fiches PDF n'ont pas été régénérées.

Références : Taimuri G., Matusiak J., Mikkola T., Kujala P., Hirdaris S. (2020), Ocean Engineering 218:108103, tableau 7 et éq. 26 ; docs/10_physique.md § 5.9, § 5.10, § 5.13 ; docs/recherches/j5_petits_fonds_squat.md.
