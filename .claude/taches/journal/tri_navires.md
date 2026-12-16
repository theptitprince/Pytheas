<!-- ETDEL © 2026 — journal : retrait des navires en double, E-Flexer et VLCC TI Africa (16/12/2026) -->
# tri_navires : compte rendu

Chantier `chantiers\tri_navires`, branche `chantier/tri_navires`, partie de 88677af, remise à jour sur `main` 7fc8c97 le 16/12/2026. Rien poussé, rien fusionné dans `main`.

Décision d'ETDEL (16/12/2026) : garder le Côte d'Opale et le KVLCC2, supprimer `ferry_eflexer` et `petrolier_vlcc`, ne cacher aucun navire.

## Résultat
| Commit | Contenu |
|---|---|
| 9c93a1d | Étape 1 : fiche autonome du Côte d'Opale ; famille « copie » d'`estimer_navire` retirée |
| 5896b23 | Étape 2 : retrait de `ferry_eflexer` ; banc, scénarios, tests, exemples et Phileas sur le Côte d'Opale ; table de remplacement |
| 99f5cf5 | Étape 3 : retrait de `petrolier_vlcc` et de `modeles_tiers\navires_recus\ti_africa_ulcc` |
| 00a9ee8 | Phileas : boucle vide et constantes orphelines laissées par l'étape 2 |
| d9aa437 | Étape 4 : consignes, README, CHANGELOG |
| 1f91e5d | Rapport, outils de remise à jour, contrôle E1 et E2 noté dans la fiche |
| e38dc46 | Étape 5 : navires nommés par leur type et leur longueur, table de remplacement |
| 040903c | Étape 5 : consignes, tableaux, README, CHANGELOG |
| d44bc7a | Fusion de `main` 7fc8c97, scénarios et tests arrivés passés au Ferry 215 m |

Seize navires : quatorze joués et deux maquettes.

## Étape 5 : navires nommés par leur type et leur longueur
Décision d'ETDEL (16/12/2026), transmise par l'orchestrateur : type et longueur hors tout arrondie au mètre, aucun nom de navire réel ; le navire gardé de la classe E-Flexer est « Ferry 215 m ». Les étapes 1 à 4 ci-dessous le nomment encore Côte d'Opale, son nom d'alors.

| Ancien identifiant | Nouvel identifiant | Nom affiché | Longueur hors tout | Source du modèle 3D |
|---|---|---|---|---|
| `peche_chalutier` | `chalutier_16` | Chalutier 16 m | 15,95 m | généré par Phileas |
| `peche_chalutier_20m` | `chalutier_20` | Chalutier 20 m | 20 m | `peche_smal_fishing_trawler` : gogiart |
| `peche_chalutier_use` | `chalutier_24` | Chalutier 24 m | 24 m | `peche_salt_beaten` : Moon Moon |
| `conteneurs_blandine_delmas` | `conteneurs_176` | Porte-conteneurs 176 m | 176,29 m | `blandine_delmas` : PM3D |
| `conteneurs_elance` | `conteneurs_294` | Porte-conteneurs 294 m | 294 m | `container_ship` : RBI |
| `conteneurs_cma_cgm_marco_polo` | `conteneurs_396` | Porte-conteneurs 396 m | 396 m | `cma_cgm_marco_polo` : @SeaArchitecture |
| `ferry_hiroshima` | `ferry_108` | Ferry 108 m | 108 m | généré par Phileas |
| `ferry_barfleur` | `ferry_158` | Ferry 158 m | 157,65 m | `barfleur` : @SeaArchitecture |
| `ferry_pride_of_kent` | `ferry_180` | Ferry 180 m | 179,7 m | `pride_of_kent` : iPierre |
| `ferry_cote_d_opale` | `ferry_215` | Ferry 215 m | 214,5 m | `knossos_palace` : phaxmodels |
| `ferry_hiroshima_maquette` | inchangé | Maquette de ferry 3 m | (Lpp 3 m) | généré par Phileas |
| `kvlcc2` | inchangé | VLCC 320 m | 333 m (ESTIME ; Lpp 320 m) | généré par Phileas |
| `kvlcc2_l7` | inchangé | Maquette de VLCC 7 m | (Lpp 7 m) | généré par Phileas |
| `petrolier_panamax` | `petrolier_260` | Pétrolier 260 m | 260 m | `tanker_suezmax` : Art Blender |
| `transporteur_voitures_k` | `porte_voitures_200` | Porte-voitures 200 m | 200 m | `k_line` : inconnu |
| `roulier_coraggio` | `roulier_199` | Roulier 199 m | 199 m | `coraggio` : PM3D |
| `ferry_eflexer` | retiré, lu comme `ferry_215` | — | 214,5 m | généré |
| `petrolier_vlcc` | retiré, lu comme `kvlcc2` | — | 320 m | `ti_africa_ulcc`, retiré |

- **KVLCC2** : affiché « VLCC 320 m », comme demandé. C'est sa Lpp publiée ; à la règle stricte (L_OA arrondie, 333 m ESTIME) ce serait « VLCC 333 m ». Les rapports du banc nomment les navires par leur identifiant, `kvlcc2` : rien à ajouter entre parenthèses.
- **Identifiants gardés** : `kvlcc2`, `kvlcc2_l7`, `ferry_hiroshima_maquette` (références et variantes du banc de validation). `ferry_hiroshima`, l'échelle réelle jouée, est renommé.
- **Physique** : comparaison de chaque fiche avec 88677af, valeur par valeur : seuls changent le nom affiché et le nom du gabarit 3D (plus `[fiche]`, `[sources]` et `[estimation]` du Ferry 215 m, étape 1).
- **Gabarits de Phileas** renommés : `petrolier`, `ferry_215`, `ferry_108`, `chalutier_16`. Les deux fiches KVLCC2 et les deux d'Hiroshima sont donc touchées sur ces deux lignes seulement, nom et gabarit.
- **Table de remplacement** : quinze anciens identifiants. Une livrée nommée est gardée si le navire renommé l'a toujours. Elle sert aussi au rejeu des navires de trafic ajoutés en direct.
- **Anciens dossiers** : la construction copie `navires\` dans `_SIMU_ESSAI` sans rien effacer. Les anciens dossiers y resteront ; la liste des navires les ignore désormais. Ils peuvent être effacés à la main.
- **AIS** : le nom est le nom affiché en majuscules, coupé à 20 caractères (« FERRY 215 M », « PORTE-CONTENEURS 396 »). L'indicatif est fictif, tiré du nom d'instance. Deux navires du même modèle ont le même nom AIS : voir la demande d'ETDEL sur le nom des cabines, transmise à l'orchestrateur.
- **Noms réels restants** : question ouverte 10 du document 40, relevée sur les vues de profil. Aussi : `modeles_tiers\navires_recus\<nom du modèle>`, `source_navire` et `[sources]` des fiches, les manifestes d'import (sources).

## Remise à jour sur `main` (7fc8c97, les sept autres branches)
- **Conflits** (20 fichiers), tous de renommage sauf un : version de `main` prise, puis `remplacer.py`. Les deux scénarios de Port 2000 gardent les noms et les en-têtes de `retrait_decoupage` : `manche_ferry_215_darse` et `manche_ferry_215_eure` ; mes `port_2000_ferry_215_*` disparaissent. Document 40, § 8.6 : les deux apports gardés (officier debout derrière le pupitre, puis les cotes du Ferry 215 m). Document 00 : un côté en CRLF dans git, l'autre en LF ; fusion refaite après remise en LF.
- **Tests arrivés portés au Ferry 215 m** : `test_ouvrages_monde.py`, `test_nom_ais.py`, `test_heure_a_chaud.py`, `test_monde_pyramide.py`. Aucune cote à adapter : `test_ouvrages_monde.py` se sert du contour lu dans la fiche.
- **Noms réels saisis comme nom AIS d'exemple** (« Côte de Nacre », « Côte d'Opale », « Cœur de Lion ») : remplacés par « Navire école », « Baie d'Étretat », « Cœur de mer » dans `test_nom_ais.py`, `verifier_preparation_poste.gd` et deux exemples de protocole.
- **Nom AIS** : le champ `nom_ais` de l'exercice passe avant le nom par défaut (nom affiché en majuscules) ; tenu par `test_nom_ais.py`.
- **Table de remplacement** : les préparations viennent d'un fichier de scénario, donc de `lire_scenario`, qui l'applique. Les cabines enregistrées ne nomment aucun modèle, seulement un type (« ferry », « petrolier »), inchangé.
- **Fichiers d'ETDEL**, chargés sur des copies :
  - `12345.toml` : `conteneurs_cma_cgm_marco_polo` lu `conteneurs_396`, message au journal ; nom d'instance gardé, nom AIS « PORTE-CONTENEURS 396 » ; marée convertie, PM le 21/06/2026 à 04:11 UTC (début 10:00, `maree_pm_h` −5,817), coefficient 120 et port gardés ; aucun motif de refus ;
  - `etat.json` : la Cabine 1 (deux places, dix instruments) et les deux écrans sont relus, fichier non modifié au chargement ;
  - `test.toml` : refusé, zone `le_havre` retirée, comme avant.

## Étape 0 : inventaire
| Où | Quoi | Classement |
|---|---|---|
| `navires\ferry_eflexer\navire.toml` | sources, méthodes, calages de la physique, `[fiche]`, `[sources]` | porté dans la fiche du Côte d'Opale |
| idem, `[vent]`, `[postes_de_vue]`, `[silhouette]`, `[apparence]` et ses cinq livrées nommées, vues | propres au modèle généré | supprimé (le fardage est rappelé dans l'en-tête de la fiche, les calages ayant été faits avec lui) |
| `navires\petrolier_vlcc`, `navires_recus\ti_africa_ulcc` | fiche, modèle, fichier reçu, vues | supprimé |
| `outils\estimer_navire.py` | famille `bi` (Barfleur, Pride of Kent, Coraggio) : référence lue dans la fiche de l'E-Flexer | porté : référence lue dans celle du Côte d'Opale |
| idem | famille `copie` | supprimée, plus aucun navire ne s'en sert |
| `banc_essais\` | conditions, remarques, E1, E2, E8, E4-1, E4-7, E4-9, E4-10, E4-11, E4-13, E4-19, E3, E5-3, E5-4 | porté |
| `banc_essais\scenarios\` | quatre fichiers `*_eflexer_*`, quatre scénarios radar, commentaires du chalutier | porté, quatre fichiers renommés |
| `tests\` | 38 fichiers | porté |
| `commun\exemples_protocole\` | 23 exemples au modèle `ferry_eflexer` | porté ; `navires_pas_variable` régénéré du serveur |
| `outils\holtrop.py`, `outils\mesure_charge.py` | nom de la carène, navires du banc de charge | porté |
| Phileas, gabarit `ferry_eflexer` | timonerie et ailerons fermés du Côte d'Opale conduit, posés sur son modèle reçu | gardé, renommé `ferry_cote_d_opale` |
| Phileas, rubans ondulés (`vagues_livree.gdshaderinc`, clés `vagues*`) | livrée du seul E-Flexer | supprimé |
| `docs\recherches\ferry_eflexer_estime.md` | dossier de construction | gardé, renommé `ferry_cote_d_opale_estime.md` |
| Commentaires de `serveur\`, `commun\`, `outils\`, Phileas et des fiches estimées qui disent « E-Flexer » | la classe, à laquelle le Côte d'Opale appartient | gardé |
| *Stena Estrid*, *Stena Edda*, *Galicia*, *Côte d'Opale* ; références visuelles `eflexer_*.webp` ; `eflexer_pas_symetrique.md` | navires réels de la classe, sources | gardé |
| Nom d'instance `eflexer` (exemples de protocole, lignes de commande des README) | nom d'un navire dans un exercice, pas un modèle | gardé |
| `.claude\taches` (93 fichiers), `docs\essai_etdel` (11 fichiers), anciennes entrées du CHANGELOG | archives | gardé tel quel |
| `docs\captures\accueil_2026-12` | vues prises avec l'E-Flexer | gardé, légende du README en accord ; à refaire un jour |

Cabines d'exemple (`bibliotheque\cabines`) : aucune ne nomme l'un des deux navires.

## Étape 1 : Côte d'Opale autonome
- Fiche écrite par script à partir du texte de celle de l'E-Flexer (sections de physique avec leurs sources), de `[vent]`, `[ais]`, `[postes_de_vue]`, `[silhouette]`, `[contact]`, `[apparence]`, `[modele_3d]` et `[pilote]` du Côte d'Opale. Contrôle du script : toutes les valeurs lues égales à celles d'avant, et celles de la physique égales à celles de l'E-Flexer.
- `[estimation]` retirée : `estimer_navire` lancé sans nom ne réécrit plus cette fiche.
- Les calages cités en commentaire (ΔC_A, pas du transmetteur et du combinateur, τ_eff) ont été faits avec le fardage du modèle généré : c'est écrit dans l'en-tête de la fiche, avec ses valeurs et le contrôle refait sur le fardage actuel.
- Livrées nommées non portées : elles peignent notre coque générée, pas le modèle reçu.
- Modèle 3D : ni réimporté ni touché, échelle figée.
- Les onze fiches estimées se régénèrent à l'identique avec la nouvelle référence de la famille `bi`.

## Étape 2 : choix à connaître
- **Conditions du banc.** L'E-Flexer faisait ses girations et zig-zags sur le modèle complet (résistance de l'air comprise), le Côte d'Opale sans elle, comme tous les autres. Il garde ses conditions : ses résultats et ses empreintes ne bougent pas. E1 et E2 se font sur le modèle complet. L'exception `MODELE_COMPLET`, qui ne servait qu'à l'E-Flexer, est retirée.
- **Table de remplacement** : `bibliotheque.NAVIRES_REMPLACES`, appliquée par `lire_scenario`. Une livrée nommée du navire retiré est vidée. Message au journal du serveur au chargement par le poste instructeur, sur la sortie d'erreur avec `--scenario` ou `--preparation`.
- **Rejeu** d'une ancienne session E-Flexer : elle se charge et se rejoue, plus au bit près. Le fardage change, donc la résistance de l'air (essai sur une copie de `2026-12-14_171311_preparation` : écart dès le départ, au 14e chiffre du régime).
- `manche_*` : `retrait_decoupage` a renommé `port_2000_eflexer_maquette` en `manche_eflexer_darse` et `port_2000_eflexer_eure` en `manche_eflexer_eure` ; ici ils s'appellent encore `port_2000_cote_d_opale_*`.

## Cotes adaptées dans les tests et les consignes
| Grandeur | E-Flexer | Côte d'Opale | Cause |
|---|---|---|---|
| Gîte, vent de 40 nœuds par le travers (`test_vent.py`, § 5.7) | 2,6° | 2,2° | A_L 4 855 m² au lieu de 5 331, centre plus bas |
| Antenne radar par défaut (document 20) | 31,6 m | 30,0 m | toit de la timonerie à 25,0 m |
| Yeux de la timonerie (§ 8.6) | 25,5 m, x = +76 m | 23,9 m, x = +83,1 m | relevés sur le modèle reçu |

`[ais] type_navire = 60` a reçu sa source en commentaire. La question ouverte 2 du document 40 (recul de la façade de l'E-Flexer) est retirée, sans objet.

## Preuves
- **Banc J1 du Côte d'Opale, fiche seule changée** : rapport identique à celui d'avant, à la ligne du temps de calcul près.
- **Banc J1 du Côte d'Opale, état final** : toutes les manœuvres identiques, les douze lignes OMI conformes. S'ajoutent E1 (22,21 nœuds à 85 % de la puissance, 22,56 à 90 %, conforme), E2 (18,31 nœuds sur une ligne, conforme) et E8 (conforme). L'E-Flexer donnait 22,19, 22,54 et 18,30 nœuds : la différence vient du fardage.
- **Maillages de Phileas** (contrôle hors dépôt, sans fenêtre) : les quatorze navires joués ont les mêmes maillages avant et après, vus du dehors et du dedans ; seuls les deux navires retirés manquent.
- **`coherence_navires3d`** : 6 166 vérifications, 0 défaut. Le Côte d'Opale n'est plus dans sa liste, réservée aux modèles générés : sa timonerie intérieure donne 0 défaut, son dehors 14, attendus, ses plages étant relevées sur le modèle reçu.
- **Scénarios du banc** : les dix se chargent.
- **Serveur réel** : `manche_cote_d_opale_maquette`, 5 s, `PRET`, code 0.
- **Enregistrements d'ETDEL** (lus, rien écrit) : les dix qui nomment l'E-Flexer, `test.toml` et neuf sessions, se lisent avec le message. Trois d'entre eux sont dans la zone `le_havre`, retirée, et ne se lanceront pas pour cette raison.
- **Banc complet** (état de l'étape 4, 1f91e5d, sur une copie figée ; l'étape 5 ne change que des noms) : 25 essais, 200 mesures, 121 conformes, 0 écart consigné, 0 non conforme, 79 relevés. Les essais que le Côte d'Opale passait déjà sont identiques, sauf E4-15 et E4-16 (navires à `[estimation]`), remplacés par E4-7 et E4-11 de l'E-Flexer. Contre l'E-Flexer d'avant, les seuls écarts viennent du fardage : marche arrière −21,55 nœuds au lieu de −21,53, gîte sous 40 nœuds de travers 2,2° au lieu de 2,6°, pilote à 0,09° près.
- Rapports d'avant et d'après : `Pytheas\enregistrements\tri_navires` du chantier (hors git).
- **Étape 5** : tests rapides hors serveur et protocole, 1 983 passés, 1 sauté, 4 xfail ; 694 passés pour les scénarios et le protocole ; les dix fiches estimées se régénèrent à l'identique ; 28 maillages identiques ; serveur réel sur `manche_ferry_215_maquette`, 5 s, `PRET`, code 0 ; les 18 scénarios et sessions d'ETDEL se lisent.
- **Après la fusion de `main`** (d44bc7a) :
  - suite rapide `-m "not lent" tests`, `tests/serveur` compris : 2 773 passés, 1 sauté (`test_monde_carte_radar.py` : zone `essai_monde` absente), 4 xfail connus, 168 lents écartés, en 10 min ;
  - tests lents ciblés, fiche de manœuvre et empreintes du banc : 21 passés ;
  - banc J1 du Ferry 215 m et du KVLCC2 : rapports identiques à la référence, à la ligne du temps de calcul près ;
  - dix fiches estimées régénérées à l'identique ;
  - Godot sans fenêtre, aucun défaut : `coherence_navires3d` (6 166 vérifications), protocole (213 trames valides, 251 refusées), point de vue timonerie, secteur de vue, étoiles, reconnexion, préparation, configurateur, onglets cochés, trafic, prise du navire, tuiles du monde (362 sur 362) ;
  - recul du point de vue du Ferry 215 m : 1,15 m, réglable de −1,93 à +2,85 m, mer vue à 55 m de l'étrave (limite 429 m) ;
  - serveur réel 5 s : `manche_ferry_215_maquette`, `_darse`, `_eure` et la copie de `12345.toml`, `PRET`, code 0.

## Contrôle des anciens identifiants
`git grep` des quinze anciens identifiants hors de `.claude`, `docs\essai_etdel` et du CHANGELOG : seulement la table et son test.

## À changer dans CLAUDE.md (orchestrateur)
1. Premier paragraphe : « Navire de validation : KVLCC2. Premier navire joué : ferry classe E-Flexer. » → « Navire de validation : KVLCC2 (« VLCC 320 m »). Premier navire joué : « Ferry 215 m » (`ferry_215`, d'après la classe E-Flexer). »
2. Commandes : `essai_eflexer_petits_fonds.toml` → `essai_ferry_215_petits_fonds.toml`.
3. Règle 10 : « Noms, logos et livrées réels de navires admis (dépôts privés, usage réservé à ETDEL et son cercle proche) ; » → « Navires nommés par leur type et leur longueur (« Ferry 215 m », `ferry_215`), aucun nom de navire réel dans un nom, un titre ou un identifiant ; un navire réel se cite comme source ; logos, livrées et noms peints des modèles reçus laissés tels quels en attendant la décision d'ETDEL (dépôts privés, usage réservé à ETDEL et son cercle proche) ; »
4. Jalon en cours : « jugement du Côte d'Opale étiré de 8,8 % » → « jugement du Ferry 215 m étiré de 8,8 % ».

## État pour une reprise
- Tout est commité ; aucun processus en cours. Reste à l'orchestrateur : fusion dans `main`, suite complète sur le `main` final, CLAUDE.md, reconstruction de `_SIMU_ESSAI`.
- Si `main` avance encore : `git merge main`, version de `main` pour un conflit de renommage, puis `remplacer.py .` depuis la racine (`--sec` pour voir sans écrire). Il ne touche ni les README, ni le CHANGELOG, ni les archives.
- **À retirer de `_SIMU_ESSAI\Pytheas` après la reconstruction**, qui ne purge pas :
  - `navires\` : `conteneurs_blandine_delmas`, `conteneurs_cma_cgm_marco_polo`, `conteneurs_elance`, `ferry_barfleur`, `ferry_cote_d_opale`, `ferry_eflexer`, `ferry_hiroshima`, `ferry_pride_of_kent`, `peche_chalutier`, `peche_chalutier_20m`, `peche_chalutier_use`, `petrolier_panamax`, `petrolier_vlcc`, `roulier_coraggio`, `transporteur_voitures_k` ; garder `ferry_hiroshima_maquette`, `kvlcc2`, `kvlcc2_l7` ;
  - `bibliotheque\scenarios\` : `essai_eflexer_petits_fonds.toml`, `manche_eflexer_maquette.toml`, `port_2000_eflexer_eure.toml`, `port_2000_eflexer_maquette.toml`.

## Non vérifié
- Suite complète : jamais menée au bout sur cette branche ; des 168 tests lents, seuls les 21 ci-dessus ont été joués sur l'état final.
- Banc complet : joué à l'étape 4, pas refait après la fusion (J1 et empreintes refaits).
- Phileas dans une vraie fenêtre, mise en page de la fiche PDF, construction compilée.

## Références
### Documents utilisés
- `docs\40_navires.md` § 8, `docs\10_physique.md` § 5.4, 5.7, 5.13 et 5.15, `docs\00_cadre.md`, `docs\90_organisation.md`.
- `Pytheas\navires\ferry_eflexer\navire.toml` et `ferry_cote_d_opale\navire.toml` à 88677af ; `docs\recherches\ferry_cote_d_opale_estime.md`.
- `Phileas\navires3d\modele_tiers.gd`, `navire_3d.gd`, `gabarits.gd`, `livree.gd`.
- Journal `retrait_decoupage` (branche `chantier/retrait_decoupage`).

### Documents utiles
- DFDS, *Côte d'Opale delivered to DFDS* (17/05/2021) ; NI Ferry Site, fiche de *Stena Estrid* ; Deltamarin, *Stena Estrid* (adresses dans la fiche du navire).
- UIT-R M.1371, types de navire de l'AIS.
