<!-- ETDEL © 2026 — journal : retrait des navires en double, E-Flexer et VLCC TI Africa (16/12/2026) -->
# tri_navires : compte rendu

Chantier `chantiers\tri_navires`, branche `chantier/tri_navires`, partie de 88677af. Rien poussé, rien fusionné.

Décision d'ETDEL (16/12/2026) : garder le Côte d'Opale et le KVLCC2, supprimer `ferry_eflexer` et `petrolier_vlcc`, ne cacher aucun navire.

## Résultat
| Commit | Contenu |
|---|---|
| 9c93a1d | Étape 1 : fiche autonome du Côte d'Opale ; famille « copie » d'`estimer_navire` retirée |
| 5896b23 | Étape 2 : retrait de `ferry_eflexer` ; banc, scénarios, tests, exemples et Phileas sur le Côte d'Opale ; table de remplacement |
| 99f5cf5 | Étape 3 : retrait de `petrolier_vlcc` et de `modeles_tiers\navires_recus\ti_africa_ulcc` |
| 00a9ee8 | Phileas : boucle vide et constantes orphelines laissées par l'étape 2 |
| d9aa437 | Étape 4 : consignes, README, CHANGELOG |

Seize navires : quatorze joués et deux maquettes. `kvlcc2`, `kvlcc2_l7`, `ferry_hiroshima`, `ferry_hiroshima_maquette` : aucun fichier touché.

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
- **Banc J1 du Côte d'Opale, état final** : toutes les manœuvres identiques, les sept critères OMI conformes. S'ajoutent E1 (22,21 nœuds à 85 % de la puissance, 22,56 à 90 %, conforme), E2 (18,31 nœuds sur une ligne, conforme) et E8 (conforme). L'E-Flexer donnait 22,19, 22,54 et 18,30 nœuds : la différence vient du fardage.
- **Maillages de Phileas** (contrôle hors dépôt, sans fenêtre) : les quatorze navires joués ont les mêmes maillages avant et après, vus du dehors et du dedans ; seuls les deux navires retirés manquent.
- **`coherence_navires3d`** : 6 166 vérifications, 0 défaut. Le Côte d'Opale n'est plus dans sa liste, réservée aux modèles générés : sa timonerie intérieure donne 0 défaut, son dehors 14, attendus, ses plages étant relevées sur le modèle reçu.
- **Scénarios du banc** : les dix se chargent.
- **Serveur réel** : `manche_cote_d_opale_maquette`, 5 s, `PRET`, code 0.
- **Enregistrements d'ETDEL** (lus, rien écrit) : les dix qui nomment l'E-Flexer, `test.toml` et neuf sessions, se lisent avec le message. Trois d'entre eux sont dans la zone `le_havre`, retirée, et ne se lanceront pas pour cette raison.
@BANC@
@SUITE@

## Reste le nom `petrolier_vlcc`
C'est aussi le nom du gabarit de pétrolier de Phileas (`gabarits.gd`), écrit dans les fiches du KVLCC2 et de sa maquette, à ne pas toucher, et dans quatre fiches de navires de charge comme secours. Il reste donc dans ces fiches, `gabarits.gd`, l'exemple `navires_livree.json`, `PROTOCOLE_RESEAU.md`, le document 40 et `j8_navires_3d.md`. Le renommer demanderait une ligne `[apparence]` dans les deux fiches KVLCC2, sans effet sur la physique.

Contrôle : `git grep -nE "ferry_eflexer|petrolier_vlcc" -- . ":!.claude" ":!docs/essai_etdel"`. `ferry_eflexer` : seulement la table et le CHANGELOG.

## À changer dans CLAUDE.md (orchestrateur)
1. Premier paragraphe : « Premier navire joué : ferry classe E-Flexer. » → « Premier navire joué : ferry du type Côte d'Opale, classe E-Flexer. »
2. Commandes : `essai_eflexer_petits_fonds.toml` → `essai_cote_d_opale_petits_fonds.toml`.

## État pour une reprise
- Remise à jour sur `main` avant la fusion (cette branche passe la dernière) : `git merge main` ; pour un conflit dû au seul renommage, prendre la version de `main` ; puis, depuis la racine du chantier, `python .claude\taches\journal\tri_navires\remplacer.py .` (renomme modèles, scénarios et texte ; `--sec` pour voir sans écrire), et depuis `Pytheas`, `python ..\.claude\taches\journal\tri_navires\exemple.py` si le message `navires` a changé. Refaire ensuite le `git grep` ci-dessus, les tests rapides et le contrôle Godot.
- Les scénarios de `retrait_decoupage` deviendront `manche_cote_d_opale_darse` et `manche_cote_d_opale_eure` par le même script.
- `remplacer.py` ne touche ni les README, ni le CHANGELOG, ni les archives.
@ETAT@

## Non vérifié
@NONVERIF@

## Références
### Documents utilisés
- `docs\40_navires.md` § 8, `docs\10_physique.md` § 5.4, 5.7, 5.13 et 5.15, `docs\00_cadre.md`, `docs\90_organisation.md`.
- `Pytheas\navires\ferry_eflexer\navire.toml` et `ferry_cote_d_opale\navire.toml` à 88677af ; `docs\recherches\ferry_cote_d_opale_estime.md`.
- `Phileas\navires3d\modele_tiers.gd`, `navire_3d.gd`, `gabarits.gd`, `livree.gd`.
- Journal `retrait_decoupage` (branche `chantier/retrait_decoupage`).

### Documents utiles
- DFDS, *Côte d'Opale delivered to DFDS* (17/05/2021) ; NI Ferry Site, fiche de *Stena Estrid* ; Deltamarin, *Stena Estrid* (adresses dans la fiche du navire).
- UIT-R M.1371, types de navire de l'AIS.
