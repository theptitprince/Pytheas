<!-- ETDEL © 2026 — journal de fusion_monde, lot base (AIRE_MIN, base_poole, base_southampton, base_solent), agent monde_socle, 08/12/2026 -->
# fusion_monde, lot base : AIRE_MIN, Poole, Southampton, Solent

## État pour une reprise
- 08/12 : étapes 1 à 4 faites (mesure, deux passes, coutures, balisage, base_solent) ; rien ne tourne ; aucun verrou à moi.
- Reste à l'orchestrateur : `base_couture.py` (sonde à 0,5 m, § 2 ; la couture Poole/Southampton s'arrête), la Test
  (dérivés), 4 flotteurs à la PM95 (§ 3, échec attendu à la recette).
- Relancer : depuis `Pytheas\monde_production`, `SIMU_SOURCES=D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU\sources_monde`,
  `PYTHONPATH=D:\CLAUDE_CODE\_SIMU\chantiers\fusion_monde\Pytheas`, `.venv\Scripts\python.exe -m outils.monde_socle.base_terre --zone <z>`,
  puis `base_fonds --zone <z>`, `outils.monde_s57.derives --zone <z>`, `outils.monde_s57.exporteur --zone <z>`, `base_couture <a> <b>`.

## 1. Effet d'AIRE_MIN (564be9e)
Méthode, sans écrire de maître : la nouvelle `terre_mer` ne fait qu'ajouter des morceaux < AIRE_MIN coupés par la
limite ; l'ancienne règle est donc la nouvelle sortie filtrée par AIRE_MIN. Prouvé à l'identique (`equals_exact`, terres,
digues, jetées, côte) contre le module de 564be9e^ sur base_poole (40 terres contre 41) et base_fecamp. Mesuré par les
chemins réels des appelants : `base_terre.terres_de` sur la fenêtre (maître, avec le refiltrage des biefs) et sur le
rectangle de `base_fonds.terre_de` (mailles de terre tramées), `squelette.terre_mer` sur l'emprise des zones fines
(`squelette.dessiner`, seulement avec `--ecraser`) et sur la boîte de `fonds.Milieux` (mailles `dehors`, seul emploi :
`grille.trame`).
- 36 fenêtres de base + `base` : **seul le maître de base_poole change** (1 terre de 0,260 m² à 473 453,9 / 609 784,9,
  voie OSM 680981913, le but du changement). MNT : morceaux en plus sur le rectangle de base_southampton (12,2 et
  55,9 m²) et base_wight (73,2 m²), **0 maille de terre changée** ; aucun autre.
- Zones fines (gelées), `fonds.Milieux` : seine_estuaire, 1 morceau de 0,062 m² hors patch, **0 maille changée** ;
  antifer, havre_bassins, le_havre, port_2000, seine_aval : rien. **Aucune zone fine gelée ne change.**
- Hypothétique (`squelette --ecraser`, jamais lancé sur un maître gelé) : port_2000 aurait 3 terres de plus (1,6, 37,2
  et 8,0 m² vers 604 130–604 257 / 470 888–471 091).
## 2. base_poole et base_southampton
Suite de `base_tuile 9/253/172` et `9/253/171 --a-blanc`, lancée à la main jusqu'à `base_couture` (relevé d'octets,
grilles, monde, donnees_moteur, paquet, recette, preuve non lancés : laissés à la chaîne entière de l'orchestrateur) :
`base_terre`, `base_fonds`, `derives`, `exporteur` pour base_poole, base_southampton et base_solent, deux passes depuis la
tête 44a9499 (`derives.py` de travail de l'autre agent, diff e4a86b41c3c8 aux deux passes, inchangé entre elles).
**Deux passes aux mêmes octets** (maîtres, MNT, `derives_u3.gpkg`, cellules) :

| fenêtre | maître.gpkg | MNT | derives_u3.gpkg | cellule |
|---|---|---|---|---|
| base_poole | 3f53d73e (avant 01c7cde9) | 1abf1688 (fiche, inchangé) | 487c337c | XX3POOLE 1b08f323 |
| base_southampton | a73a9195 (avant c7644071) | 7d8840e1 (fiche, inchangé) | 80de7906 | XX3SOUTH abad4ebb |
| base_solent | 20edf41a (avant 3efe822f) | 489f6e6b (fiche, inchangé) | 02af4b0f | XX3SOLNT 4b956e64 |

- base_poole : 41 terres (+1, BPOO-LNDARE-0041, 0,26 m², triangle de 1,65 m sur le bord Nord, 0,32 m de profondeur),
  146 côtes (+1), balisage (§ 3). Contrôles de `base_terre` passés (couverture sans trou, côtes terre à gauche),
  `derives` (176 sondes, 185 276 points d'isobathe) et `exporteur` passés.
- Coutures (`base_couture`, sur les maîtres de la passe 2) :
  - **Wight/Poole** : passée. MNT mer 5 mailles > 1 mm, 3,65 cm au plus (**I** ; « fond égal au bit avant comblage »
    repris de 10009ff, non reprouvé ici, MNT inchangés) ; terre 0,41 cm (**D**) ; carte 70 m
    discordants en 49 tronçons, le plus long 49 m (isobathe 0, 38 128–38 177 m ; **B**).
  - **Large Hurd/Poole** : passée. MNT égal au bit ; carte 85 m en 17 tronçons, le plus long 79 m (isobathe 50 ; **B**).
  - **Poole/Southampton** : **bouts de côte 13 contre 13, appariés à 10 mm au plus (réglé par 564be9e)**. L'outil s'arrête
    ensuite sur « terre face à de l'eau » de 28 238,4 à 28 240,1 m : base_poole « eau », base_southampton « terre ». Cause
    mesurée : la sonde de `base_couture.de_part_et_d_autre` est à `DECALAGE` = 0,5 m du bord, et la terre de Poole n'y a
    que 0,32 m de profondeur ; les deux maîtres ont de la terre au bord sur le même tronçon (28 238,43–28 240,08 m côté
    Poole, 28 238,39–28 240,16 m côté Southampton). Défaut de l'outil, pas des maîtres ; `base_couture.py` hors de mon
    périmètre : remède proposé à l'orchestrateur (juger chaque tronçon par la terre posée sur le bord, à
    `TOLERANCE_LIMITE`, et non par un point à 0,5 m). **Tant que l'outil n'est pas repris, cette couture s'arrête
    (code 1) et `base_tuile` avec elle.** Le morceau est bien dans la cellule : LNDARE de XX3POOLE, 0,257 m², mêmes
    sommets. Terre posée sur le bord, sur tout le bord : mêmes intervalles des deux côtés à 14 cm près (7 tronçons de
    terre, de 0 à 40 789 m). Le reste lancé à part (`carte`, `mnt` de l'outil) : MNT égal au bit (mer 3 463 mailles,
    terre 12 417) ; carte 72 m en 31 tronçons : isobathe 0 de 48 m (29 930–29 978, **B**) ; tranches de 1 à 3 m
    (**B**, obliques) ; **non classés à la lettre** : terre/estran de 5 m à 28 237–28 242 (le même morceau, lu par la
    sonde à 0,5 m) et de 6 m à 30 353–30 359 (terre au bord à 30 356,39 contre 30 356,25 : côte oblique lue à 0,5 m) ;
    3 m à 28 183–28 186, même cas, B.
  - **Southampton/Solent** : passée. MNT égal au bit (mer, rivières, terre). Carte 186 m en 46 tronçons, dont la Test :
    31 821–31 965 m (144 m, Southampton estran contre Solent 2–5 m) et 31 965–31 978 m (13 m, 0–2 contre 2–5) ; isobathes
    0 et 2 m de Southampton sans pendant à 672 et 542 m. Deux tranches d'écart : **hors classe** (côté sûr, Southampton
    moins profond), MNT égal : la cause est dans les dérivés (`derives.py`, autre agent), non corrigée ici.

## 3. Balisage (règle (g))
- `base_poole.toml` et `base_southampton.toml` : `shom_balisage` et `osm_overpass_manche` dans `[mentions].registre`,
  comme base_wight et base_solent. **Déclarer renverse une retenue voulue** : Southampton ne les nommait pas depuis le
  01/12 (tâche monde_base_253_171, après la règle (g) et la décision du 29/11), parce que SG 8 a son fond à la PM95 ;
  le commentaire de la fiche le garde, avec la mesure du 08/12.
- `base_balisage --essai` : 125 bien gardées, 29 bien écartées sur 154 (le jeu étiqueté ne porte ni Poole ni
  Southampton). `essai_squelette` : passé.
- Balisage écrit par `base_terre` : Poole BOYLAT 68, BOYCAR 5, BOYISD 1, BOYSAW 1, BOYSPP 15, TOPMAR 16, LIGHTS 28, FOGSIG 3,
  RTPBCN 1 ; écartés 51 (44 BOYLAT sans CATLAM ou BOYSHP, 2 BOYSPP sans BOYSHP, 1 feu sans SIGPER, 4 « eaux de port, hors
  zone fine »). Southampton BOYLAT 20, BOYCAR 2, BOYSPP 35, TOPMAR 20, LIGHTS 21 ; écartés 7 (4 eaux de port, 3 attributs).
- **Écart pour la recette (non corrigé, hors de mon périmètre)** : critère de `recette.bouees` approché sur le MNT
  (fond de la maille contre ZH et PM95 du lieu au point) : 4 flotteurs ont leur fond **à** la PM95 du lieu, eau
  rabaissée à elle par `base_fonds.py:843` (`~terre & (z > pm95)` → pm95) ; la recette veut `cote < PM95` :
  BPOO-BOYLAT-0022 « 36 » (50,70503° N 1,99643° O) et BPOO-BOYLAT-0030 « 34 » (50,70493° N 1,99317° O), fond 0,6549 m NM =
  PM95 ; BPOO-BOYLAT-0045 « SHM » (50,72243° N 1,41007° O), 1,2788 contre 1,2785 ; BSOT-BOYLAT-0005 « SG 8 »
  (50,90305° N 1,43997° O), 1,7734 = PM95 (déjà relevé le 01/12). Les autres : Poole 58 en eau, 29 sur l'estran ;
  Southampton 45 et 11 ; aucun sur la terre ; tout flotteur au-dessus du ZH du lieu (Poole 32, Southampton 12, Solent 34)
  est couvert par une DEPARE à DRVAL1 < 0 de `derives_u3.gpkg`. Les 4 à la PM95 échoueront donc à la recette. Remède à décider (outil `base_fonds` ou critère de la recette, ou chenal de
  la fiche) : aucun cas particulier, aucune source retirée.

## 4. base_solent
- Cause : le catalogue de la banque porte aujourd'hui un modèle LITFLT (`flottant_feu`) ; le maître versionné avait
  `x3d_modele` nul pour BSOL-LITFLT-0001 (OSM node/672436720), `banque_choisir.choisir` levant alors LookupError. Sur les
  maîtres de base qui portent du balisage, c'est le seul écart entre `x3d_modele` et `choisir` (contrôle sur tous).
- Remède : `base_terre --zone base_solent` sur la tête, sans changement de code. Maître : une seule valeur change
  (LITFLT_P.x3d_modele : nul → `flottant_feu`, comparaison table par table). MNT à l'empreinte de la fiche. Deux passes aux
  mêmes octets (§ 2).

## Commits
- bc1ede8 : fiches base_poole et base_southampton (balisage déclaré), maîtres base_poole, base_southampton, base_solent
  (SHA à `HEAD` vérifiés égaux aux deux passes), journal.
- suivant : commentaire de la fiche base_southampton (retenue du 01/12 gardée), journal.

## Texte proposé pour `docs/30_monde.md` § 7.5.2 (non modifié)
« base_wight n'en nomme aucune tant que … (BWIG-BOYLAT-0020) » ne tient plus : base_wight, base_solent, base_poole et
base_southampton nomment toutes deux sources. Proposé : « Toutes les fenêtres de la base les nomment (base_poole et
base_southampton depuis le 08/12/2026). »

## Non vérifié
- La date d'arrivée de `flottant_feu` au catalogue (l'historique greffé du dépôt unique ne la montre pas).
- Recette, preuve et table des octets : non lancées (chaîne entière de l'orchestrateur). Le critère des bouées est
  approché sur le MNT, pas sur les grilles du monde ni sur les DEPARE de la cellule.
- `CATALOG.031` réécrit par mes `exporteur` pendant que l'autre agent rejouait ses dérivés : refait par la chaîne.
- La zone `essai` non mesurée (zone fictive du banc) ; le MNT de base_wight non refait (0 maille mesurée seulement).
- Aucune vue.
## Références
Utilisés : tâche `fusion_monde`, journal `fusion_monde` § 2.1 ; `docs/30_monde.md` § 7.5.2 (balisage flottant de la
base, règle (g)), § 7.10.5, décision « tuile de base sans gel à part » ; journaux `monde_base_253_171`,
`monde_base_253_172` ; outils `squelette`, `base_terre`, `base_fonds`, `base_couture`, `base_balisage`, `derives`,
`exporteur`, `base_tuile`, `banque_choisir`, `recette`. Utiles : `docs/90_organisation.md` § 14.6.
