<!-- ETDEL © 2026 — journal de la sous-tâche fusion_monde / seine_aval (agent monde_s57), 08/12/2026 -->
# fusion_monde : maître seine_aval après la coupure du 07/12, corrections de la question 79, rejeu

## État pour une reprise
- **Fini** (08/12, 10 h 45) : maître refait et commité (2fe97dc), deux passes aux mêmes octets ; gel 4 non posé, à
  ETDEL. Rien ne tourne, verrou `build\verrous\seine_aval.verrou` retiré.
- Reste, hors de ce périmètre : la 3D de la zone (`grilles`, `monde` sur les tuiles du contour, vues `[vues_3d]`), par
  monde_3d, avant de montrer le gel 4 à ETDEL ; le coffre (§ 2).
- Rejouer la chaîne S-57, depuis `Pytheas\monde_production`, avec
  `SIMU_SOURCES=D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU\sources_monde` et
  `PYTHONPATH=D:\CLAUDE_CODE\_SIMU\chantiers\fusion_monde\Pytheas` : `.venv\Scripts\python.exe -m outils.monde_s57.<outil>`
  avec `fonds seine_aval`, `terre seine_aval --ecraser`, `derives --zone seine_aval`, `exporteur --zone seine_aval`,
  `releve_carte seine_aval --cellule`, `apercu --zone seine_aval`. **Pas `navigation --ecraser`** : il donne au coffre
  RPJ-MORFAC-0029 le modèle `bouee_tonneau`, que `outils/monde_3d/generer.placements` refuse (§ 3) ; `terre` s'arrête
  alors au gel 3, c'est voulu.

## 1. Ce que la coupure a laissé (07/12, 22 h 05)
SHA-256 : `maitre.gpkg` e7383306… (HEAD df5edd4d…), `mnt_maitre.tif` 173449b6… (HEAD bdc77e5c…, MNT du gel 2),
fiche 92fc0ac9…. Copie dans le scratchpad de la session (`coupure\`).
- **GeoPackage** : `PRAGMA integrity_check` ok (coupure et HEAD). Écart à HEAD, table par table : un `terre --ecraser`
  complet avec la fiche modifiée, rien d'autre :
  - `LNDMRK_P` RPJ-LNDMRK-0003 (pylône de Radicatel) : `x3d_modele` `pylone_radicatel`, `x3d_cap` 68,8 ;
  - `LIGHTS_P` +1 : RPJ-LIGHTS-0024, feu d'obstacle aérien FR000010179200003 sur le pylône (COLOUR 3, LITCHR 2, SIGPER 3,0,
    VALNMR 2,0, HEIGHT 130,5, `id_support` LNDMRK-0003 ; question 80) ;
  - `BUISGL_P` +1 : RPJ-BUISGL-3579, clocher de Quillebeuf (`clocher_quillebeuf`, cap 1,9, CONVIS 2, HEIGHT 31,3,
    « sommet à 34,46 m au-dessus du NM » au MNS à 1 m) ;
  - `BUISGL_A` RPJ-BUISGL-2728 (église) : HEIGHT 11,65 → 21,65, motif de `[terre.bati.hauteurs]` (le rejeu « à faire »
    de 9e6f517) ;
  - `ids` +2 (4960, 4961) ; 5 tables vides ajoutées par `mettre_au_gabarit` (`BOYISD_P`, `BOYSAW_P`, `LITFLT_P`,
    `LITVES_P`, `RTPBCN_P` : gabarit de `main`).
  Sain : l'écriture était allée au bout. Le rejeu depuis HEAD rend **les mêmes octets** (e7383306) : la coupure avait
  laissé exactement ce que la chaîne produit.
- **MNT** : même profil, mêmes étiquettes, même transformation ; **3 mailles** différentes, cause au § 3 :
  (635 077,5 / 470 517,5) 5,49 → −5,27 ; (635 077,5 / 470 512,5) 5,52 → −5,15 ; (635 082,5 / 470 512,5) 5,40 → −5,25 m NM.
- **Fiche** : se lit (`tomllib`) ; `cap` 68,8 et 1,9 = `x3d_cap_vrai_deg` des fiches des modèles ; date et CONSPONC du
  clocher = sa fiche. Sommet du clocher : 34,46 m NM mesuré par `terre` (MNS à 1 m, plus haute maille dans le rayon
  de 5 m), 33,94 m NM à la question 79 ; le modèle (26,82 m) posé par `generer.placements` à 7,13 m NM culmine vers
  33,95 m NM : écart de 0,5 m au sommet du maître, non arbitré.

## 2. Question 79, état de chaque correction
| Correction | État | Où |
|---|---|---|
| Pylône de Radicatel, modèle en treillis | **faite** : modèle à la banque, branché par la fiche (`modele`, `cap` 68,8) ; `generer.placements` le pose (cote 4,84 m NM) | `banque/remarquables/pylone_radicatel.*`, fiche `[terre.amers."FR000010179300003"]`, 2fe97dc |
| Feu d'obstacle aérien du pylône | **fait** (question 80) : RPJ-LIGHTS-0024 posé par `terre.feu_obstacle` | `terre.py`, 2fe97dc |
| Clocher de l'église de Quillebeuf | **fait** : modèle à la banque, `[[terre.ajouts]]` BUISGL_P, CONVIS 2 proposé ; posé par `generer.placements` (7,13 m NM) | `banque/remarquables/clocher_quillebeuf.*`, fiche, 2fe97dc |
| Toit à pans de l'église (RPJ-BUISGL-2728) | **fait** : `[terre.bati.hauteurs]` (9e6f517), rejoué ici (HEIGHT 21,65) | fiche, 2fe97dc |
| Bouée-tonneau du coffre RPJ-MORFAC-0029 | **bloquée** : modèle `bouee_tonneau` fait (catalogue, `s57` MORFAC CATMOR 7) ; `navigation --ecraser` le choisit, mais `generer.placements` le refuse (MORFAC hors de `generer.balise`, le modèle n'est pas un remarquable). Le coffre sort en cylindre flottant sans modèle. Remède côté monde_3d, au choix de l'orchestrateur : `a_modele`/`placements` admettent un modèle de balisage pour un coffre, ou la clé `s57` sort de l'entrée du catalogue. Même piège pour PDM-MORFAC-0012 (port_2000) au prochain `navigation --ecraser` | `outils/monde_3d/generer.py:338-343, 431-435`, `banque/catalogue.json` (hors périmètre) |
| Coffre CATMOR 7 rendu flottant | **fait** (monde_3d) : cylindre flottant, `flottants.glb`, contrôle `monde.controler_rayons` | `generer.py:186-188, 315`, `monde.py:892` |
| Rayon des MORFAC par CATMOR | **fait** (monde_3d) | `generer.RAYONS_CATMOR`, `sol.py:162`, `monde.controler_rayons` |
| Bâti au bord de l'eau (question 78) | **fait** (monde_3d) : posé au plus bas de la seule partie à terre quand l'eau couvre au plus la moitié du pied (`PART_EAU_MAX` 0,5, ESTIME) ; RPJ-BUISGL-3239 concerné | `outils/monde_3d/bati.py:111-115, 309-314` |
| Table `SISTAW_P` (trois signaux de marée) | **bloquée** : défaut de la question 74 (non posés jusqu'à la décision d'ETDEL) ; le gabarit est une interface (agent principal) ; touche `generer`, `donnees_moteur`, `maitre_essai` (hors périmètre) ; SCAMIN de SISTAW (UOC, tableau 2.5) non relevé ; Phileas et `rendu_s57` ne lisent pas SISTAW | — |

Hors question 79, relevé au gel 4 (journal `monde_seine_aval_gel4`) et toujours là : le motif de RPJ-SILTNK-0798 et
0642 donne pour « BD TOPO » l'égout et le faîtage déjà abaissés au MNS (`outils/monde_s57/bati.py`). Non corrigé : le
texte de `ecart_motif` de le_havre et port_2000 changerait aussi, maîtres hors de ce périmètre.

## 3. Rejeu
- **Cause des 3 mailles du MNT** (gel 2) : `fonds.devant_quais`, lecture étroite de la face de quai (côté eau pris comme
  le serveur), arrivée par `main`, absente de 9e6f517. Prouvé : `fonds` seul sur le maître de HEAD rend le MNT
  173449b6. Journal de `fonds` : « 3 nœuds devant les faces passés au pied », face RPJ-SLCONS-0017 (quai, CATSLC 6,
  coté 5,40 m NM, près du pieu RPJ-MORFAC-0037) ; « 37 segments sur 59 au côté eau indécis, ignorés » ; « 3 nœuds du
  côté eau à plus de 2,5 m dans la terre du maître, laissés à terre : RPJ-SLCONS-0017 (3) ». Règle générale, appliquée à
  la lettre ; écart au MNT du gel 2 à dire à ETDEL. Les tables du gel 2 ne changent pas (contrôle de `fonds`).
- **Passe d'essai `p1` avec `navigation --ecraser`** (journaux `build/journaux/seine_aval/p1_*`) : écartée (§ 2,
  coffre). Identifiants : aucun perdu ni renuméroté.
- **Passes A et B** (`build/journaux/seine_aval/{A,B}_*.log`), depuis le maître de HEAD, outils de HEAD sans
  modification (`git status outils/` vide aux deux passes), toutes les étapes en code 0 :

| Étape | Contrôles | Chiffres |
|---|---|---|
| `fonds` | 23 « ok » | squelette inchangé depuis le gel 1 hors écarts admis (OBJNAM de SLCONS-0115 et 0125) ; 1 177 réservoirs sur 1 178 posés ; profils : chenal 6,2 m sous le ZH ; paliers sous 5 % |
| `terre --ecraser` | 24 « ok » | écarts au gel 3 : LNDMRK-0003 et LIGHTS-0024 (admis par l'outil) ; 3 562 bâtiments, 1 178 réservoirs, 62 hors ; 2 amers au sommet LiDAR à 0,5 m, LNDMRK-0003 estimé ; 3 modèles de la bibliothèque à leur cap |
| `derives` | 13 « ok » | 20 433 points d'isobathe, aucun plus profond que les neuf mailles du MNT autour |
| `exporteur` | 37 « ok » | XX5RADPJ (303 056 o) et XX4RPAPP (216 259 o), édition 1 ; GDAL sans avertissement ; 54 aides et amers ; M_COVR étendue (CATCOV 2) jusqu'à LNDMRK-0002, RADSTA-0001, BUISGL-3579 ; 4 626 bâtiments hors de la zone à données |
| `releve_carte --cellule` | 1 « ok » | isobathe 0 : médiane 1,2 m, 95 % sous 6,5 m (carte → cellule 6,3 m), maximum 13,0 m : **égal au gel 2** (critère des 95 % sous 6 m non tenu, connu) ; aucun estran de la cellule hors du plan |
| `apercu` | — | 38 aperçus `cellule*` |

- **Empreintes, identiques aux passes A et B** (SHA-256, 12 premiers) : maître e738330630c6 (= coupure), MNT
  173449b61829, `derives.gpkg` 7250e1581497, `derives_u4.gpkg` f9c706a3aaad, XX5RADPJ 1d15098dd4a2, XX4RPAPP
  48eb8c5d35b5, CATALOG.031 5cbcd4b8b839. Face au journal du gel 4 (dérivés 4c4a5304 / 2b3fe056, XX5RADPJ 11289bc1,
  XX4RPAPP 664286a2), tout change : causes possibles, non séparées une à une : les 3 mailles, `derives.py` de `main`
  (règle 64, demi-pas), `exporteur.py` de `main` (M_COVR étendue, branche covr), objets neufs (LIGHTS-0024, BUISGL-3579).
  XX3SAVAL (02/12) n'est pas refaite par cette chaîne.
- `generer.placements` sur le maître final : passe (vigie 4,36 m, pylône 4,84 m, clocher 7,13 m NM ; pas de variante à
  l'échelle).
- Commits : abb34cb, 944a58f (journal), **2fe97dc** (fiche, `maitre.gpkg`, `mnt_maitre.tif`). Aucun outil modifié.

## 4. Gel 4 : ce qu'ETDEL doit regarder (sans geler)
1. **Écart au MNT du gel 2** : 3 mailles devant le quai RPJ-SLCONS-0017 passées de +5,5 à −5,2 m NM (lecture étroite de
   la face de quai). Vue : `build/apercus/seine_aval/cellule_s09.png` (secteur S09), OpenCPN sur XX5RADPJ.
2. **Inventaire des amers** : `build/rapports/seine_aval_amers.md` (pylône au modèle, clocher ajouté, vigie).
3. **Feu d'obstacle du pylône** : Fl R, 20 éclats/min, 2 M, foyer 130,5 m (ESTIME de la question 80 ; 30 éclats/min en
   bord de Seine à trancher). OpenCPN.
4. **Clocher de Quillebeuf** : CONVIS 2 proposé ; sommet 34,46 m NM au maître contre 33,95 m au modèle posé.
5. **Cellules** XX5RADPJ, XX4RPAPP dans OpenCPN (`build/enc/ENC_ROOT`), aperçus `build/apercus/seine_aval/cellule_*.png`,
   `plan_shom_cellule_*.png`, `cellule_plan_*.png`.
6. **Vues 3D** `[vues_3d]` (`terre_pylone`, `terre_vigie`, `terre_coffre_0029`, `terre_quillebeuf`…) : **à refaire par
   monde_3d** (`grilles`, `monde` sur les tuiles du contour) ; le coffre y sera un cylindre flottant générique, pas le
   tonneau (§ 2).
7. Décisions en attente : `SISTAW_P` (question 74), coffre (§ 2).

## Non vérifié
- 3D de la zone non refaite (hors périmètre) ; aucune vue 3D regardée ; OpenCPN et Phileas non ouverts.
- Aperçus produits mais non regardés un à un.
- Attribution des changements des dérivés et cellules à chacune de leurs causes.
- Effet de `devant_quais` sur les autres cellules (outil commun de `main`, hors de cette tâche).

## Références
Utilisés : tâche `.claude\taches\fusion_monde.md` et son journal ; `docs/30_monde.md` § 7.8.1 et questions 74, 78, 79,
80 ; journaux `monde_seine_aval_chiffrage_defauts`, `monde_seine_aval_gel4`, `monde_seine_aval_decisions_gels` ;
`config/zones/seine_aval.toml` ; outils `monde_s57/{fonds,navigation,terre,derives,exporteur,releve_carte,apercu}.py`,
`monde_3d/{generer,monde,bati,sol,banque_choisir}.py` ; `banque/catalogue.json`, `banque/remarquables/{pylone_radicatel,
clocher_quillebeuf}.json` ; `outils/monde_recette/octets.py` (`gpkg_egal`). Utiles : `.claude/agents/monde_s57.md`.
