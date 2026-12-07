<!-- ETDEL © 2026 — audit : zéro hydrographique du lieu ou du Havre, dans Pytheas et Phileas -->
# Audit : zéro hydrographique du lieu ou du Havre (30/11/2026)

Lecture seule. Pytheas `main` (le dépôt est à 1671de2, fusion `chantier/estime_mak` ; la tâche citait 8dad577), Phileas 2578e83, monde `manche` f31e776bc272. Script : `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\69f6e167-4ea8-4c8e-a90f-da233cf78496\scratchpad\zh\audit_zh.py` (ZH.f32 et PM95.f32 lus par `pytheas.commun.maree.surface`, fonds lus par `_bathymetrie_pyramide` sans `charger_zone` pour ne rien écrire dans `carte/mer`, marée par `maree.maree` au coefficient 95 sur une période).

## Mesures

`monde.json` : `niveaux.zh` = −4,79 m NM, `pm95` = +3,15 m NM (site du Havre). Le serveur prend ce ZH partout : `zone.py:741`, `maree_monde.py:253` (`MareeMonde.zh`), `champs.py:262` (`surelevation = niveau − monde.zh`).

| Point | ZH du lieu | Écart (ZH lieu − ZH monde) | Fond (m NM) | Sonde vraie (ZH lieu) / cote de la grille (ZH monde) | Marée C95 publiée / vraie au-dessus du ZH du lieu |
|---|---|---|---|---|---|
| Brighton 50,770 N 0,120 W | −3,43 | **+1,36 m** | −13,82 | 10,39 / 9,03 | BM +1,95 / +0,59 ; PM +7,76 / +6,40 |
| Dunkerque 51,08 N 2,30 E | −3,24 | **+1,55 m** | −18,53 | 15,29 / 13,74 | BM +2,06 / +0,51 ; PM +7,70 / +6,15 |
| Dunkerque 51,065 N 2,35 E | −3,21 | **+1,58 m** | −17,94 | 14,73 / 13,15 | BM +2,08 / +0,50 ; PM +7,68 / +6,10 |
| Le Havre (site RAM) | −4,79 | 0,00 | — | égales | égales |

(51,05 N 2,35 E tombe à terre dans la grille ; deux points en eau pris à côté.)

## Endroit par endroit

| # | Endroit | Zéro employé | Verdict |
|---|---|---|---|
| 1 | Champ `maree` du flux `monde` : `publication.py:924-935` → `champs.py:258-263` | ZH du monde (−4,79) | **Juste** pour son usage. La vue 3D (`Phileas/poste/passerelle_3d.gd:923`, `:697-742`, `decor_tuiles` à −(marée + zh)) le reconvertit en NM avec le même `niveaux.zh` de `monde.json` : niveau de la mer = niveau NM du modèle, exact partout. Le libellé « au-dessus du ZH de référence de la zone » dit vrai ; ce n'est pas une hauteur de marée au sens de la carte locale. |
| 2 | Poste instructeur, panneau Environnement, ligne « Marée » du navire : `publication_champs.py:152-153` → `panneau_environnement.gd:798-799` (« x m au-dessus du ZH ») | ZH du monde | **Défaut** : affiche une hauteur au-dessus du ZH du Havre, lue comme hauteur de marée locale. Trop haute de 1,36 m à Brighton, 1,55 à 1,58 m à Dunkerque (BM C95 à Brighton : +1,95 m affichés pour +0,59 m vrais). |
| 3 | Poste instructeur, couche « Marée » de la carte et sa légende : `publication_champs.py:104,112` (grille, cm) → `grille_champs.gd:116`, `legende_champs.gd:100` (« au-dessus du ZH ») | ZH du monde | **Défaut**, mêmes écarts. Les couleurs de la couche portent aussi le saut de ZH (dégradé faussé d'Ouest en Est). |
| 4 | Poste instructeur, courbes de marée des ports (message `marees`) : `publication_champs.py:186-238` | ZH du lieu (ZH.f32 au port ; repli ZH du monde si la surface manque) | **Juste**. `zh_ign69` des ports aussi (NM_IGN69 + ZH du port). Les courbes des ports et la ligne « Marée » du navire (n° 2) ne parlent donc pas du même zéro : à Brighton Marina, 1,36 m d'écart entre les deux au même instant. |
| 5 | Physique : hauteur d'eau `champs.py:265-293` (cote + marée), sondes `publication.py:540-561`, `hsq`, alerte d'échouage, sondeur `capteurs/mesures.py:85-92` | ZH du monde des deux côtés | **Juste** : cote = zh − altitude et marée = niveau − zh, le ZH s'annule ; hauteur d'eau = niveau − fond, NM. Le sondeur mesure sous le transducteur, sans zéro. |
| 6 | Radar : `capteurs/radar/processus.py:679,700,721,757`, `grille.py` (relief au ZH, eau au-dessus du ZH) | ZH du monde des deux côtés | **Juste** (s'annule). |
| 7 | Vue 3D, mer et abri : `pytheas/commun/mer.py` (cote au ZH du monde), `Phileas/poste/vue3d/abri.gd:55`, `vagues.gdshaderinc:66` (cote + marée) | ZH du monde des deux côtés | **Juste** (s'annule). |
| 8 | ECDIS, Chart Dangers et Crossing Safety Contour : `Phileas/poste/ecdis/dangers_ecdis.gd:172` (DRVAL1 < contour), `veille_ecdis.gd` | sonde S-57 au ZH du lieu contre Safety Contour réglé | **Juste par construction** : l'ECDIS ne compare que les attributs des cellules (DEPARE, DRGARE, SOUNDG), jamais une profondeur calculée ni la marée. Les cellules de la base sont au ZH du lieu (`docs/30_monde.md` § 7.4, Angleterre et Belgique « au ZH du lieu » ; plancher des grilles = ZH du lieu − DRVAL1, § 7.12). Non vérifié sur une cellule à Brighton. |
| 9 | Carte du poste instructeur (rendu S-57) : `pytheas/outils/rendu_s57.py:213` (VALSOU) | ZH des cellules (lieu) | **Juste**. |
| 10 | Carte en tuiles des cabines : `pytheas/outils/carte_tuiles.py:303-306` | ZH par secteur (ancien format J11c, `ecarts_zh`) | Sans objet sur `manche` (pas de `carte/tuiles` ; la carte 2D de la cabine n'y montre que les balises). À reprendre quand les tuiles de carte seront produites sur la pyramide : la grille ne porte que le ZH du monde, il faudra ZH.f32 pour les sondes affichées (écart 1,36 m à Brighton, 1,55 m à Dunkerque, sondes affichées trop faibles). |
| 11 | Outils de contrôle Phileas `outils/verifier_monde_reseau.gd:153`, `verifier_tuiles_monde.gd:67,229,300` | ZH du monde | Juste (contrôle de la cohérence du n° 1). |

Hors question (même famille, question 59 de `docs/30_monde.md`) : le seuil « à terre » `cote_terre = zh − pm95` (`zone.py:835`, `champs.py:149-177`, `mer.py:79`) et le décor radar `_decor_monde` (`zone.py:840-857`, sommet = HEIGHT + PM95 − ZH) prennent la PM95 du Havre (+3,15 m) : à Brighton la PM95 du lieu est +2,97 m (−0,18 m), à Dunkerque +2,89 à +2,92 m (−0,23 à −0,26 m). Le ZH s'y annule ; seule la PM95 est constante.

## Conclusion

Aucun calcul physique, radar ou d'affichage 3D n'est faux : partout où une hauteur « au-dessus du ZH » est reconvertie en NM, c'est par la même constante. Le défaut est à l'affichage du poste instructeur (n° 2 et 3) : la « Marée » du navire et la couche « Marée » sont comptées depuis le ZH du Havre, contrairement aux courbes des ports (n° 4), qui prennent le ZH du lieu. Écart : 0 au Havre, +1,36 m à Brighton, +1,55 à +1,58 m à Dunkerque (valeurs affichées trop hautes). Remède le plus court, non codé : retrancher dans `publication_champs.py` (lignes 104 et 153) l'écart ZH du lieu − ZH du monde lu par `surface("ZH", …)`, comme le fait déjà `_zh_ports`, sans toucher au champ `maree` du flux `monde` (n° 1), que la vue 3D emploie au ZH du monde.

## Références

Documents utilisés :
- `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` (Verticale) ; `docs/30_monde.md` § 7.3 (niveaux, l. 73-79), § 7.4 (fonds de la base, l. 194-202), § 7.12 (grilles, l. 705), question 59 (l. 1039) ; question 58 (l. 1038).
- Pytheas : `pytheas/commun/maree.py`, `pytheas/commun/zone.py`, `pytheas/commun/bathymetrie.py`, `pytheas/commun/mer.py`, `pytheas/serveur/environnement/champs.py`, `pytheas/serveur/environnement/maree_monde.py`, `pytheas/serveur/publication.py`, `pytheas/serveur/publication_champs.py`, `pytheas/serveur/capteurs/mesures.py`, `pytheas/serveur/capteurs/radar/processus.py`, `pytheas/outils/rendu_s57.py`, `pytheas/outils/carte_tuiles.py`.
- Phileas : `poste/passerelle_3d.gd`, `poste/vue3d/abri.gd`, `poste/vue3d/vagues.gdshaderinc`, `poste/ecdis/dangers_ecdis.gd`, `poste/ecdis/veille_ecdis.gd`, `instructeur/environnement/panneau_environnement.gd`, `grille_champs.gd`, `legende_champs.gd`.
- Monde `manche` : `monde.json`, `maree/ZH.json` et `ZH.f32`, `maree/PM95.f32`, `maree/VE.*`, `maree/ME.*`, `tuiles/index.json` et grilles.

Documents utiles :
- `pytheas/commun/PROTOCOLE_RESEAU.md` (messages `monde`, `champs`, `marees`).
- `docs/50_postes.md` (poste instructeur, page Environnement).
