<!-- ETDEL © 2026 — journal de la tâche fusion_monde (orchestrateur du monde), 07/12/2026 -->
# fusion_monde : rapport (tenu à jour à chaque étape)

Chantier `chantiers\fusion_monde`, branche `chantier/fusion_monde`, départ f3079be (monde 0fc43c5735c4).
Commandes depuis `Pytheas\monde_production` avec `.venv\Scripts\python.exe -m …`, et à chaque commande :
`SIMU_SOURCES=D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU\sources_monde` et
`PYTHONPATH=D:\CLAUDE_CODE\_SIMU\chantiers\fusion_monde\Pytheas`.

**Quel `pytheas` est importé** : l'environnement commun (`.venv`, jonction vers `_SIMU\Pytheas\monde_production\.venv`)
installe `pytheas` en éditable depuis `_SIMU\Pytheas` (dossier principal). Sans rien, `import pytheas` donne
`D:\CLAUDE_CODE\_SIMU\Pytheas\pytheas\__init__.py` (0.29.0). Avec le `PYTHONPATH` ci-dessus, il donne
`D:\CLAUDE_CODE\_SIMU\chantiers\fusion_monde\Pytheas\pytheas\__init__.py` (vérifié) : toute la chaîne tourne ainsi,
sans toucher l'environnement commun.

## État pour une reprise
- **08/12, 10 h 30 — reprise après la coupure du 07/12 vers 22 h** (PC éteint, orchestrateur et trois sous-agents
  interrompus). Aucun processus python ne tourne ; verrou périmé `build\verrous\isobathes.verrou` (07/12 20 h 50) retiré.
- Étape en cours : **2 (remèdes)** ; seine_aval fait (2fe97dc). Lancés ensuite : agent B (derives : mesure règle 64, Tancarville, la Test ; journal `fusion_monde_derives.md`) et agent C (squelette AIRE_MIN, base_poole/southampton/solent ; journal `fusion_monde_base.md`). Mise en ordre des lots non commités laissés par la coupure :
  - dettes du déménagement : relues, essais passés, `registre.py` rejoué (112 jeux, aucune ligne changée) → commit 7cf6d4b ;
  - `derives.py` + `essai_derives.py` (règle 64 à Poole : `suivre_mnt` ; contrôle des points d'isobathe au demi-pas dans
    `deriver`) : essais passés (7/7) → commités tels quels, effet sur les autres cellules **non mesuré** (à faire, § 2.2) ;
  - `squelette.py` + `essai_squelette.py` (AIRE_MIN sur la terre entière, couture Poole/Southampton) et `terre.py`
    (réécriture sans effet du feu d'obstacle) : essai passé → commités, effet sur les 36 maîtres de base **non mesuré** ;
  - maître `seine_aval` (fiche, `maitre.gpkg` écrit à 22 h 05 min 33 s, `mnt_maitre.tif` à 22 h 05 min 02 s) : **non
    commité**, à contrôler et refaire depuis `HEAD` par ses outils (§ 2.3).
- `build\` : seules sorties du 07/12 après 20 h : `derives\seine_aval\*`, `enc\ENC_ROOT\{CATALOG.031,XX4RPAPP,XX5RADPJ}`,
  `rapports\seine_aval_amers.md` (et des aperçus) ; tout est refait par la chaîne (étape 4).
- Relancer : depuis `Pytheas\monde_production`, `SIMU_SOURCES=… PYTHONPATH=… .venv\Scripts\python.exe -m <module>`
  (ci-dessus) ; essais : `outils.monde_recette.test_octets`, `outils.monde_s57.essai_derives`, `outils.monde_s57.essai_squelette`.

## 1. Fusions
| Branche | Tête | Fusion | Conflits | Remarque |
|---|---|---|---|---|
| quai_c | 5540bc0 | 41caa4f | aucun | contenu déjà dans `main` (essai et 4 MNT aux mêmes blobs ; `fonds.py` de `main` le contient et va au-delà) : fusion d'ascendance, aucun fichier changé |
| covr | 9180afe | 01542ac | aucun | `exporteur.py` (+110), `test_covr.py` créé ; `test_covr` : 3 essais passés (bord commun, ordre d'export sans effet) |
| seine_aval | 9e6f517 | a6be92d | `terre.py` (commentaire de `NOMMES` : celui de `main` gardé, le feu d'obstacle aérien étant posé depuis la question 80), `registre.csv` (union, 5 lignes ajoutées : `ign_bd_ortho_seine_aval_pj`, `ign_lidar_hd_seine_aval_{maitre,bati,pylone}`, `shom_raster_marine_seine_aval_5m`) | maître au rang 102 (unique), tuiles 15/16429/11184, 15/16431/11185, 13/4107/2795 |
| manche_angl_ouest_253 | 2bf512f | 14f396f | `monde.toml`, `telecharger.py`, `registre.csv` (les deux côtés ; `emodnet_bathymetrie_poole` inscrit, origine : `telecharger.py` TABLE) ; MNT de `le_havre`, `port_2000`, `seine_estuaire` en conflit **et `havre_bassins` pris sans conflit par git** : les quatre remis à `HEAD` (diff vide vérifié) | de 2bf512f, seule l'empreinte de `base_poole.toml` (périmée ensuite, refaite) |
| manche_angl_ouest_253_171 | cbf786e | e9dadb4 | `monde.toml` (après 253 ; les deux côtés) | rang 64 ; rangs 60 à 64 uniques ; tuiles de 11 sans doublon |

Référence « avant » figée : `Pytheas\monde_production\build\sauvegardes\E_0fc43c5735c4\` (`monde`, `derives`, `enc` du monde E, 1 691 fichiers).

## 2. Remèdes et reprises
### 2.1 base_poole et base_southampton (agent monde_socle, commit 10009ff)
- MNT refaits sur la tête (comblé sur les pixels) : Poole 7bf96e0d → **1abf1688** (6 504 mailles changées), Southampton 3dd9aaa7 → **7d8840e1** (1 071) ; deux passes aux mêmes octets ; les 36 MNT présents aux octets de leur fiche.
- `base_terre.py:431-433` : « chaque eau rejoint le bord » à `TOLERANCE_LIMITE` près ; sur les 36 maîtres de base, seule Southampton change de verdict.
- Coutures : Wight/Poole 21 → 5 mailles (Colwell, 3,65 cm, classe I) ; Large Hurd/Poole égale au bit ; Poole/Southampton : bouts de côte 11 contre 13 (voie OSM 680981913, morceau de 0,26 m² sous `squelette.AIRE_MIN`) **hors classe** ; Southampton/Solent : la Test, carte côté sûr hors classe (dérivés moins profonds que le MNT le long de la Test).
- Balisage : les deux fiches ne déclarent pas les sources de balisage, contre la règle (g) (« toute fenêtre de la base ») : à reprendre.
- Maître de `base_solent` : ne se refait pas aux octets sur la tête (`x3d_modele` du seul LITFLT) ; fichier versionné gardé.

### 2.3 Maître seine_aval (agent monde_s57, 2fe97dc ; détail : `fusion_monde_seine_aval.md`)
- Ce que la coupure avait laissé était sain et complet (rejeu depuis `HEAD` : même GeoPackage à l'octet, e7383306) :
  pylône de Radicatel au modèle (cap 68,8) et son feu d'obstacle RPJ-LIGHTS-0024, clocher de Quillebeuf
  (RPJ-BUISGL-3579, CONVIS 2), église RPJ-BUISGL-2728 HEIGHT 11,65 → 21,65.
- MNT 173449b6 : 3 mailles devant la face RPJ-SLCONS-0017 (635 080 / 470 515) de +5,5 à −5,2 m NM, cause prouvée :
  `fonds.devant_quais` (lecture étroite de la face de quai, arrivée de `main`), règle appliquée à la lettre. **Le MNT
  n'est plus celui du gel 2** (tables gelées inchangées) : à dire à ETDEL.
- Deux passes (fonds, terre --ecraser, derives, exporteur, releve_carte --cellule) aux mêmes octets, contrôles passés.
  `navigation --ecraser` écarté : il choisit `bouee_tonneau` pour le coffre RPJ-MORFAC-0029, que `generer.placements`
  refuse (MORFAC hors des classes de balisage de `generer.balise`) ; navigation du gel 3 gardée. Même piège pour
  PDM-MORFAC-0012 au prochain `navigation --ecraser` de port_2000.
- Question 79 : tout fait sauf la bouée-tonneau du coffre (ci-dessus) et `SISTAW_P` (question 74, attend ETDEL).
- Gel 4 non posé (à ETDEL).

## 2bis. Remèdes
## 3. Dettes du déménagement
- 7cf6d4b : `chemins.py` (`PRINCIPAL` : un chantier, dont `.git` est un fichier, trouve `_SIMU` et la sauvegarde sans
  `SIMU_SOURCES` ; vérifié) ; comparaison à l'ancien découpage retirée de `donnees_moteur.controler_monde` et
  `paquet._controler_racine` ; registre : `aism_r0110`, `caterpillar_mak_vm43c_guide`, `ign_rge_alti_rouen_25m`
  inscrits (les 8 dossiers hors registre du déménagement le sont tous ; les 4 dossiers de Méditerranée sont « hors
  région ») ; `octets.py` : classes balisage, banque, `maree/*`, ouvrages et flottants, révisions du dépôt unique.
- `ign_rge_alti_rouen_25m` : aucune trace de son téléchargement (ni script, ni fiche, ni journal ; les journaux
  `monde_base_253_172`, `monde_seine_aval_carte`, `monde_seine_aval_squelette` ne font que le voir hors registre) :
  inscrit avec origine `ESTIME` (format des en-têtes identique à `ign_rge_alti_manche_25m`).
## 4. Chaîne, recette, preuve
## 5. Monde produit
## Non vérifié
## Questions pour ETDEL (avec leur défaut)
## Références
