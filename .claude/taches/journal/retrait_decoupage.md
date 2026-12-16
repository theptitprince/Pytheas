<!-- ETDEL © 2026 — retrait des anciennes zones jouables le_havre et port_2000 (ancien découpage) : classement, retraits, preuves -->
# Retrait de l'ancien découpage (chantier `retrait_decoupage`, 16/12/2026)

Départ : `main` à 88677af. Décision d'ETDEL du 16/12/2026 : les deux anciennes zones jouables sortent du projet ; les
maîtres `le_havre` et `port_2000` font partie du monde `manche` et ne se touchent pas.

## Classement des occurrences (écrit avant toute suppression)

L'ancien découpage se reconnaît à l'index des tuiles au format 1 (`niveaux`, `tuiles/1000/<i>_<j>/`), au `mobilier.json`
par tuile et à `bathy/<zone>`. Le « format 1 » de `monde.json`, `balisage.json`, du catalogue et du manifeste, lui, est
celui du monde `manche`.

### (a) Ancienne zone jouable : à retirer ou à corriger
| Où | Quoi |
|---|---|
| `Pytheas\pytheas\banc_essais\scenarios\port_2000_eflexer_*.toml` | déjà sur `zone = "manche"`, sans équivalent (chenal de Port 2000, bassin de l'Eure) : renommés `manche_*`, positions gardées |
| `tests\noyau\test_monde_pyramide.py`, `tests\scenarios\test_trafic_a_quai.py`, `exemples_protocole\scenario_supprimer.json` | noms de zones et de scénarios |
| `outils\monde_3d\donnees_moteur.py --zone` (`produire`, `controler`, `apercus`) | aucun appelant : la chaîne emploie `--monde` |
| `outils\monde_s57\paquet.py --zone` (`empaqueter`, `mentions`) | aucun appelant |
| `outils\monde_recette\recette.py --zone` (`ecrire`, `edition3`, branches sans monde de `controler`) | aucun appelant ; s'arrête en `KeyError: 'niveaux'` sur toute fenêtre de la base (journaux `monde_fusion_hurd`, `monde_canal_tancarville`) |
| `outils\monde_recette\preuve.py --zone` (`defauts`) | aucun appelant |
| `Phileas\poste\vue3d\decor_tuiles.gd`, `outils\verifier_tuiles_monde.gd`, `outils\verifier_monde_reseau.gd` | lecture de l'index au format 1 et du `mobilier.json` par tuile |
| `docs\30_monde.md`, `docs\10_physique.md`, `docs\50_postes.md` | phrases qui décrivent ces zones comme jouables ou l'ancien découpage comme un chemin possible |

### (b) Maîtres et contenu du monde `manche` : gardés
- `maitres\`, `banque\`, `config\monde.toml`, `config\zones\`, `sources\registre.csv`, `Pytheas\monde\manche`.
- Outils par maître : `squelette`, `fonds`, `navigation`, `terre`, `derives`, `apercu`, `releve_carte`, `telecharger`,
  `telecharger_lidar`, `urbanisme`, `audit_cotes`, `base_fonds`, `banque_*`, `bati_enrichi`, `pyramide`, `grilles`, `monde`.
- `maree_reelle.py`, `inventaire_bibliotheque.py` : `le_havre` y est le marégraphe ou le lieu.
- `docs\recherches\le_havre_fonds_carte_shom.md`, et les passages des consignes qui parlent des maîtres.

### (c) Douteux : gardés et listés
1. **`generer --zone` et `build\ancien_decoupage\<zone>`** : seule source et seule référence de quatre contrôles de
   `monde --controle` (`controler_ouvrages`, `controler_placements`, `controler_habillage`, `controler_sol`), que le gel 4
   de `seine_aval` exige encore en code 0 (`monde_seine_aval_gel4_3d.md`).
2. `tests\hydro\test_quai_monde.py:35` : nom d'un enregistrement d'ETDEL, non versionné ; pas une zone.
3. `docs\essai_etdel\**\serveur.log`, `CHANGELOG.md`, `.claude\taches\**` : journaux et historique.
4. `Phileas\poste\carte_tuiles.gd` et `charger_index` de `decor_tuiles.gd` : format des paquets de zone (`carte/tuiles`,
   `decor3d`), antérieur et distinct.
5. `CLAUDE.md`, « Jalon en cours » : à l'orchestrateur.
