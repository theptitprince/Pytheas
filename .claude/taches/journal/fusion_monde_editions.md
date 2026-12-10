<!-- ETDEL © 2026 — journal de l'agent monde_s57, tâche fusion_monde : cellules qui diffèrent de l'édition E (diagnostic, lecture seule sur build) -->
# fusion_monde, éditions : les cellules qui diffèrent de E

Chantier `chantiers\fusion_monde`, tête 0bbc63d. Référence : cellules du monde E,
`build\sauvegardes\E_0fc43c5735c4\monde\ecdis\ENC_ROOT` (FIDN décalés du rang, comme `build\monde`), et non
`build\enc` (les rangs des maîtres de E sont inchangés à la tête : comparaison directe, sans décalage).

## État pour une reprise
- Fait le 09/12. Rien n'a été écrit dans `build\derives`, `build\enc`, `build\monde`, les maîtres, les fiches ni le code
  (`diff -rq build\derives build\sauvegardes\derives_09_12_avant` vide en fin de travail).
- Instantané « avant » : `build\sauvegardes\derives_09_12_avant` (copie de `build\derives` du 09/12 au matin, 106 Mo).
- Scripts et sorties, scratchpad
  `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\e2adf4c3-bf66-42c0-968d-b77a02106220\scratchpad\editions\` :
  `reexport.py` (exporteur de la tête vers un dossier à part ; dérivés `tete`, `E` ou dossier ; remède M_COVR `avec` ou
  `sans`, par `limites_voisines` neutralisé), `diff2.py` (différences par classe et attributs, sens de profondeur par
  superposition DEPARE/DRGARE/LNDARE, morceau par morceau), `lnam.py` (appariement par géométrie et attributs, LNAM d'E
  des objets changés, renumérotations, EDTN/ISDT), sorties `B_tete_sanscovr\`, `C_Ederives_sanscovr\`,
  `D_Ederives_aveccovr\`, `T_tete_aveccovr\`, `sans_suivre\` (dérivés de la tête sans `suivre_mnt`), `res\`.
- Commandes : depuis `Pytheas\monde_production`, `SIMU_SOURCES=… PYTHONPATH=<chantier>\Pytheas;. PYTHONIOENCODING=utf-8
  .venv\Scripts\python.exe <script>`.

## 1. Contre-épreuve (réexport hors de build, code de la tête)
| Passe | Dérivés | Remède M_COVR (01542ac) | Résultat sur les 24 cellules |
|---|---|---|---|
| C | de E | neutralisé | **24 sur 24 aux octets de E** |
| D | de E | actif | 15 changent (covr), 9 aux octets de E |
| B | de la tête (`build\derives`) | neutralisé | 19 changent (dérivés), 5 aux octets de E |
| T | de la tête | actif | les 10 cellules à deux causes aux octets de `build\monde` (les 14 autres le sont par B ou D) |

- C prouve que rien d'autre que les dérivés et le remède M_COVR ne change les cellules : ni le reste du diff de
  `exporteur.py`, ni `squelette.py` (AIRE_MIN, 564be9e), ni le maître de base_solent (LITFLT, d849ec1 : `x3d_modele`
  n'est pas un attribut S-57), ni `base_couture.py` (16031fa, outil de contrôle), ni les fiches et `monde.toml` de la
  fusion seine_aval (a6be92d), base_poole et base_southampton (14f396f, e9dadb4) : C les lit tous.
- Les voisines neuves (base_poole, base_southampton, seine_aval) ne déclenchent le remède nulle part : D laisse
  XX3WIGHT, XX3SOLNT, XX5SESTU, XX4SEAPP aux octets de E.
- Dérivés : entre f3079be et la tête, `derives.py` n'a changé que par fba3ec9 (`suivre_mnt`, règle 64) et 70e9a11
  (coquille `xy = np.stack`) ; maîtres et MNT de ces zones inchangés (`fusion_monde_derives.md` § 1). Dérivés de la tête
  sans `suivre_mnt` (scratchpad `derives\variante.py`, sortie hors de build) face à ceux de E : **aux mêmes octets**
  pour les 11 zones rejouées ici (port_2000, seine_estuaire, base, base_flandre, base_brighton, base_douvres,
  base_hague, base_opale, base_opale_sud, base_seine_aval, base_wight ; 13 GeoPackage, 107 min) et pour les 4 du
  journal `fusion_monde_derives.md` (antifer, le_havre, base_bessin, base_solent). Tout l'effet des dérivés est donc
  celui de `suivre_mnt` (fba3ec9, dans l'état corrigé de 70e9a11), zone par zone.
- La cellule de `build\monde` est égale à D (covr seul), à B (dérivés seuls) ou à T (les deux) pour chacune des 24 :
  l'attribution est fermée aux octets.

## 2. XX3SEINE (base, rang 1, bande 3), en détail
EDTN 12 et ISDT 20261201 inchangés. 983 objets des deux côtés.
- **covr (01542ac)** : M_COVR 65000/10000001/2 (et M_NSYS 10000002, M_QUAL 10000003, même anneau) : 16 sommets posés,
  14 retirés, sur les côtés partagés avec XX3PCAEN (83 et 130 m) et XX3SAVAL (661 et 29 151 m), liste
  `covr_cotes_divergents.md` ; déplacement maximal **6,3 mm** (577 502 / 444 946), +0,11 / −0,21 m² ; le même déplacement
  emporte DEPARE 10000082 (2–5 m) et les sommets de LNDARE 10000001 sur ces côtés (0 mm à 1e-7° près). Aucun changement
  de profondeur.
- **dérivés (fba3ec9)** : DEPARE 10000084 (2–5 m) cède **695,6 m²** à la 0–2 m en 578 885 / 448 350, isobathe de 2 m
  (DEPCNT 10000319) déplacée de 29,9 m au plus, sommets des surfaces jusqu'à 45,8 m : **vers moins profond, côté sûr**.
  Effet de bord : COALNE 10000085 et 10000094, LNDARE 10000001 et 10000003, DEPARE 10000048, 10000100, 10000102 changent
  de 3 à 7 mm (nœuds posés au bout des isobathes neuves, arrondis à 1e-7°), terre/eau échangée 0,28 m² en tout.
- **Renumérotation** : 16 objets dérivés (FIDS 2 ; 15 DEPARE, 1 DEPCNT) inchangés changent de LNAM (ordre des dérivés).
- Voulu : oui pour les deux causes (règle 64 ; remède de la question 82). Non conforme au § 7.11.3 : contenu changé à
  l'édition 12.

## 3. Tableau par cellule
Lieux en Lambert Manche (x / y, m). « Sous l'arrondi » : sommets déplacés de moins de 1,2 cm (grille S-57 au 1e-7° :
11 mm en latitude, 7 mm en longitude), y compris les liserés terre/eau qu'ils découpent (moins de 2,3 m² par cellule) ;
nœuds posés aux bouts des isobathes neuves ou côtés M_COVR posés sur la grille, sans portée nautique. EDTN et ISDT
inchangés pour les 24 (lus dans DSID, tête contre E).

| Cellule (zone) | EDTN | Objets d'E changés | Cause (commit) | Où, de combien | Sens | Voulu |
|---|---|---|---|---|---|---|
| XX3SEINE (base) | 12 | 13 (+16 renumérotés) | covr 01542ac ; dérivés fba3ec9 | § 2 : 695,6 m² 2–5 → 0–2 en 578 885 / 448 350, isobathe 2 m 29,9 m ; M_COVR 6,3 mm | moins profond | oui ; édition non relevée |
| XX5LEHAV, XX4LHAPP (le_havre) | 6 | 27 chacune | covr ; dérivés | 16,4 m² 0–2 → estran en 604 796 / 471 720, isobathe 0 m 5,5 m ; M_COVR 11,1 mm (côtés de XX5P2000/XX4P2APP, 600 663 / 470 000) ; SLCONS, LNDARE sous l'arrondi | moins profond | oui |
| XX5P2000, XX4P2APP (port_2000) | 6 | 29 chacune (+51 renumérotés) | covr ; dérivés | sous l'arrondi seulement (dérivés 7,1 mm, covr 7,2 mm en 603 300 / 467 725) ; 0,001 m² 0–2 → 2–5 en 604 137 / 470 898 (covr) | neutre | oui |
| XX5SESTU, XX4SEAPP (seine_estuaire) | 1 | 5 chacune (+4) | dérivés | sous l'arrondi (6,8 mm, 614 702 / 465 411 ; quai en Seine) | neutre | oui |
| XX3DIEPP (base_dieppe) | 3 | 5 | covr seul | M_COVR et côtés partagés 11,1 mm (645 785 / 557 593 ; voisines LCAUX, LDIEP, MERSB, SAVAL) | neutre | oui ; édition non relevée |
| XX3SAVAL (base_seine_aval) | 2 | 18 (+4) | covr ; dérivés | 2 191,7 m² vers moins profond : 808 m² 0–2 → estran en 644 030 / 468 876, 798 m² 2–5 → estran et 205 m² 2–5 → 0–2 en 635 396 / 470 873, 232 et 149 m² 0–2 → estran en 635 396 / 470 849 et 634 303 / 472 130 ; isobathes 0 m 60,3 m, 2 m 33,8 m ; M_COVR 7,2 mm | moins profond | oui |
| XX3BESIN (base_bessin) | 5 | 9 | covr ; dérivés | 431,9 m² 0–2 → estran en 515 973 / 452 770, isobathe 0 m 1,2 m, sommets 29,1 m ; M_COVR 10 mm (côtés de VSAIR, 545 972 / 444 590) | moins profond | oui |
| XX3PCAEN (base_caen) | 2 | 4 | covr seul | M_COVR 5,7 mm (577 607 / 444 948, côtés de SEINE et BESIN) | neutre | oui ; édition non relevée |
| XX3VSAIR (base_val_de_saire) | 3 | 5 | covr seul | M_COVR 7,2 mm, +26,7 m² de couverture le long des côtés de BESIN (502 409 / 483 798) | neutre | oui ; édition non relevée |
| XX3MERSB (base_mers) | 1 | 4 | covr seul | M_COVR 11,1 mm, +90,2 m² le long du côté de DIEPP (26,8 km ; 696 857 / 513 374) | neutre | oui ; édition non relevée |
| XX3LDIEP (base_large_dieppe) | 2 | 4 | covr seul | M_COVR 7,1 mm, −12,0 m² (645 157 / 559 766) | neutre | oui ; édition non relevée |
| XX3WIGHT (base_wight) | 2 | 10 | dérivés seuls | 882,5 m² 0–2 → estran : 705,5 m² en 508 880 / 593 776, 124,3 m² en 509 221 / 593 753, 52,7 m² en 503 194 / 591 915 ; isobathe 0 m 26,3 m | moins profond | oui |
| XX3FLAND (base_flandre) | 2 | 5 (+45) | dérivés seuls | sous l'arrondi (7,3 mm, 746 457 / 646 608) | neutre | oui |
| XX3OPALE (base_opale) | 2 | 16 (+35) | covr ; dérivés | 563,2 m² 5–10 → 2–5 en 723 225 / 640 122, isobathe 5 m 25,6 m ; M_COVR 7 mm (côté de DOVER), 0,01 m² 30–50 → 50+ et 0,07 m² en sens inverse | moins profond (0,01 m² plus profond, sous l'arrondi) | oui |
| XX3OPSUD (base_opale_sud) | 2 | 8 (+1) | dérivés seuls | 389,8 m² 0–2 → estran en 706 353 / 612 776, isobathe 0 m 23,7 m | moins profond | oui |
| XX3DOVER (base_douvres) | 2 | 12 | covr ; dérivés | 43,8 m² 0–2 → estran en 685 729 / 654 800, isobathe 0 m 8,3 m ; M_COVR 7 mm (côté d'OPALE), 0,007 m² 20–30 → 30–50 | moins profond (0,007 m² plus profond, sous l'arrondi) | oui |
| XX3BRIGH (base_brighton) | 2 | 8 | dérivés seuls | 66,9 m² 0–2 → estran (57,1 m² en 576 615 / 620 526, 9,8 m² en 576 614 / 620 496), isobathe 0 m 8,7 m | moins profond | oui |
| XX3HAGUE (base_hague) | 3 | 21, **+2 objets** (807 → 809 ; 1 939 → 1 946 enregistrements) (+554 renumérotés) | covr ; dérivés | 790,1 m² vers moins profond autour de 479 340 / 491 550 (702,4 m² 0–2 → estran, 42,6 m² 2–5 → 0–2, 31,3 m² 2–5 → estran, 13,8 m² 5–10 → 2–5), isobathes 0 m 52,1 m (une de plus), 2 m 12,7 m, 5 m 11,1 m ; M_COVR 7,2 mm (côté de VSAIR, 494 715 / 467 874) | moins profond | oui |
| XX5ANTIF, XX4ANAPP (antifer) | 2 | 8 chacune (+6 enregistrements : 2 nœuds, 4 arêtes) | dérivés seuls | **67,8 m² estran → 5–10 m** au pied de la cale ANT-SLCONS-0106 (607 194 / 489 978), isobathes 0, 2, 5 m 2,6 m ; 1,5 m² 5–10 → estran | **plus profond : non sûr** | **non** (défaut connu, `fusion_monde.md` question 2) |
| XX3SOLNT (base_solent) | 2 | 52, **+13 objets** (1 269 → 1 282) (+442 renumérotés) | dérivés seuls | **16 799 m² estran → 0–2 m** (16 590 m² en 535 362 / 611 427, 209 m² en 524 471 / 621 092 : isobathe de 0 m neuve, d'où 1 096 m d'écart de tracé) ; 2 895 m² vers moins profond (752, 566, 555, 423, 423, 154 m² en 495 176 / 627 112, 516 825 / 618 120, 514 173 / 617 302, 536 696 / 610 501, 495 205 / 627 106, 495 209 / 627 095) ; isobathes 0 m : 129 → 136 | plus profond, conforme maille par maille (retour à r64, question 64) | oui |

Covr « seul » ou « dérivés seuls » : prouvé aux octets (B = E ou D = E, et la cellule de `build\monde` égale à D ou à B).
Deux causes : la cellule de `build\monde` est égale à T ; la part de chacune est mesurée par D et B contre E.
« Objets d'E changés » : objets d'E sans pendant exact (classe, attributs, sommets au 1e-7°) à la tête, LNAM d'E dans
`res\lnam.txt` ; « renumérotés » : objets dérivés (FIDS 2) inchangés dont le LNAM change (ordre des dérivés).

## 4. Les cinq cellules à dérivés inchangés (XX3DIEPP, XX3PCAEN, XX3VSAIR, XX3MERSB, XX3LDIEP)
- Cause unique, prouvée : le remède M_COVR (01542ac, `exporteur.limites_voisines` et `_poser_cotes_sur_grille`). B (dérivés
  de la tête, remède neutralisé) les rend aux octets de E ; D (dérivés de E, remède actif) les rend aux octets de
  `build\monde`. Ce sont cinq des 18 cellules de `covr_cotes_divergents.md`.
- Ce qui change : l'anneau de M_COVR (et M_NSYS, M_QUAL qui le partagent), et les sommets des LNDARE et DEPARE posés sur
  les côtés partagés, de 5,7 à 11,1 mm (au plus une unité de 1e-7°) ; aucune classe de profondeur ne change. C'est
  l'effet voulu du remède (bord commun des deux cellules posé sur la grille S-57).
- **Pas un défaut du code.** Le désaccord est de règle : la question 82 retient « les seize autres à leur prochaine
  édition, sans édition faite pour cela », alors que le remède fusionné joue à chaque export ; ces cinq cellules changent
  donc de contenu sans autre cause, à l'édition de E, contre le § 7.11.3 (« toute régénération publiée crée une nouvelle
  édition »). Choix pour l'orchestrateur, ci-dessous.
- Trois cellules de la liste ne bougent pas : XX3LCAUX, XX5LHBAF, XX4HBAPP (aux octets de E). `raccords`
  (lecture seule), lancé sur une copie de `build\monde\ecdis\ENC_ROOT` au scratchpad (`copie_monde\`) : passé, aucun
  recouvrement de données dans une même bande, chaque bande fine couverte par la suivante ; les côtés déplacés joignent
  donc leurs voisines restées en place, à la tolérance de `raccords`.

## 5. Le contrôle `_comparer_a_l_edition` (`paquet.py:155-178`)
- Il compare la cellule du monde à celle de `build\enc\ENC_ROOT` (dernier export par zone), pas à l'édition publiée.
  Il est aveugle dès qu'une zone est réexportée dans `build\enc` à édition égale : XX3SOLNT, réexporté le 08/12 à 12 h 11
  (agent base, d849ec1) à l'édition 2, passe le contrôle et diffère pourtant de E (16 800 m² plus profonds).
- Il s'arrête à la première cellule en écart, dans l'ordre des rangs (XX3SEINE, rang 1) : les 22 autres ne se voient
  qu'une à une, après correction de la précédente.
- Il ne connaît pas l'édition : il exige le même contenu quelle que soit l'EDTN ; une nouvelle édition voulue (EDTN + 1,
  § 7.11.3) l'arrêterait aussi (DSID différent), et un contenu changé à édition égale ne l'arrête que si `build\enc` n'a
  pas été refait. Les 23 écarts de l'orchestrateur sont donc vrais, mais le contrôle aurait laissé passer XX3SOLNT et
  ne dit pas ce qu'il faut faire (nouvelle édition ou défaut).
- Proposition (non codée) : comparer à la dernière édition publiée (cellules et `paquet.json` du monde livré
  `Pytheas\monde\manche`, ou d'une sauvegarde nommée comme `E_0fc43c5735c4`), toutes les cellules avant de conclure ;
  par cellule : contenu égal → même EDTN ; contenu changé → EDTN = publiée + 1, UPDN 0 ; cellule neuve → EDTN 1 ; sinon
  arrêt avec la liste entière. `build\enc` cesse d'être une référence.

## 6. Liste définitive des cellules dont le contenu diffère de E
24 cellules sur les 40 de E (les 16 autres aux octets de E) :
XX3SEINE, XX5LEHAV, XX4LHAPP, XX5P2000, XX4P2APP, XX5SESTU, XX4SEAPP, XX3DIEPP, XX3SAVAL, XX3BESIN, XX3PCAEN, XX3VSAIR,
XX3MERSB, XX3LDIEP, XX3WIGHT, XX3FLAND, XX3OPALE, XX3OPSUD, XX3DOVER, XX3BRIGH, XX3HAGUE, XX5ANTIF, XX4ANAPP, XX3SOLNT ;
toutes à l'EDTN de E. Plus 4 cellules neuves (XX3POOLE, XX3SOUTH, XX5RADPJ, XX4RPAPP, édition 1).
- covr seul (5) : XX3DIEPP, XX3PCAEN, XX3VSAIR, XX3MERSB, XX3LDIEP.
- dérivés seuls (9) : XX3WIGHT, XX3FLAND, XX3OPSUD, XX3BRIGH, XX3SOLNT, XX5SESTU, XX4SEAPP, XX5ANTIF, XX4ANAPP.
- les deux (10) : XX3SEINE, XX5LEHAV, XX4LHAPP, XX5P2000, XX4P2APP, XX3SAVAL, XX3BESIN, XX3OPALE, XX3DOVER, XX3HAGUE.
- Seul écart non voulu : la bande d'Antifer (XX5ANTIF, XX4ANAPP), déjà en question. Contenu changé sans changement
  d'aspect (sous l'arrondi) : XX5P2000/XX4P2APP (hors 0,001 m²), XX5SESTU/XX4SEAPP, XX3FLAND, et les cinq « covr seul ».
- Vingt fiches portent ces cellules : base, le_havre, port_2000, seine_estuaire, antifer, base_dieppe, base_seine_aval,
  base_bessin, base_caen, base_val_de_saire, base_mers, base_large_dieppe, base_wight, base_flandre, base_opale,
  base_opale_sud, base_douvres, base_brighton, base_hague, base_solent.

## Non vérifié
- Aucune vue (OpenCPN). Les liserés « sous l'arrondi » sont mesurés en surfaces reconstruites, pas regardés.
- Enregistrements en plus (comptés par type, non listés un à un) : XX3HAGUE +7 (2 objets, 2 nœuds connectés, 3 arêtes), XX5ANTIF et XX4ANAPP +6 (2 nœuds, 4 arêtes), XX3SOLNT +44 (13 objets, 12 nœuds, 19 arêtes).

## Questions pour l'orchestrateur (avec leur défaut)
1. **Remède M_COVR contre la question 82** : le remède fusionné change à chaque export 15 cellules, dont 5 sans autre
   cause. Défaut proposé : nouvelle édition (EDTN + 1, ISDT du jour) pour les 24 cellules changées, d'après le § 7.11.3,
   et la question 82 récrite (« le remède joue dès la prochaine édition du monde ») ; autre choix : ne faire jouer le
   remède que sur les cellules dont l'édition est relevée (code de plus, deux états du bord).
2. **Le contrôle `_comparer_a_l_edition`** (§ 5) : comparer à l'édition publiée et vérifier la règle EDTN au lieu de
   `build\enc` ? Défaut proposé : oui, avant la prochaine chaîne ; d'ici là, sa sortie ne prouve pas qu'une cellule
   est inchangée.
3. Renumérotation des LNAM des objets dérivés (jusqu'à 554 dans XX3HAGUE, 442 dans XX3SOLNT) d'un export à l'autre :
   admise à une nouvelle édition ; défaut : inchangé.

## Références
Documents utilisés : `.claude\taches\fusion_monde.md` ; journaux `fusion_monde.md` (§ 1, 2.5), `fusion_monde_derives.md`,
`fusion_monde_chaine.md`, `fusion_monde_base.md`, `covr_cotes_divergents.md` ; `docs\30_monde.md` § 7.8.1 (étape 12),
§ 7.11.3, question 82 ; outils `paquet.py` (`_comparer_a_l_edition`, `_cellules_monde`), `exporteur.py` (`exporter`,
`topologie`, `limites_voisines`, `_poser_cotes_sur_grille`, `_marches`, `raccords`), `derives.py` (`sortie_derives`,
`suivre_mnt`) ; Pytheas `outils\lecteur_s57.py`, `outils\iso8211.py`.
Documents utiles : `docs\90_organisation.md` § 14.6 ; S-57 éd. 3.1, partie 3, § 7.3.1 (DSID : EDTN, UPDN, ISDT) et
§ 4.7 (FRID/FOID, LNAM).
