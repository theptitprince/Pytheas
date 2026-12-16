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

## Fait

- **Scénarios** : `port_2000_eflexer_maquette` → `manche_eflexer_darse`, `port_2000_eflexer_eure` → `manche_eflexer_eure`
  (positions, caps et graines inchangés). Tests et exemple de protocole sans nom d'ancienne zone ; ce qu'ils éprouvent ne
  change pas.
- **Production du monde** : `--zone` retiré de `donnees_moteur`, `paquet`, `recette` et `preuve`, avec leurs fonctions ;
  `recette.controler` ne relit plus qu'un maître dans le monde ; option `--balisage` de `construire_blender.py` retirée
  avec son seul appelant. Section « Face aux recettes de l'édition 3 » retirée du rapport de recette.
- **Phileas** : `decor_tuiles.charger_monde` ne lit plus que l'index au format 2. `verifier_tuiles_monde.gd` et
  `verifier_monde_reseau.gd` ne contrôlent plus que la pyramide ; le contrôle des remarquables du second comparait 0
  placement à 0 sur `manche`, il en compare maintenant 190 à 190.
- **Consignes** : `docs\30_monde.md`, `10_physique.md`, `50_postes.md`, `90_organisation.md`, agent `monde_3d`, README de
  Pytheas, notice des zones, `CHANGELOG.md`. `README.md`, `LISEZMOI.md` et `REPRISE.md` de la racine : rien à corriger.

## Douteux laissés

1. **`generer --zone` et `build\ancien_decoupage`** (voir le classement). La question 35 de `docs\30_monde.md` disait que
   cette référence « tombe à la bascule » ; la bascule est faite, mais `monde --controle` s'arrêterait sans elle. Défaut :
   gardés. Les retirer, c'est réécrire quatre contrôles où la référence est mêlée à des règles vivantes, puis rejouer
   `monde --controle`, la recette et la preuve.
2. `Pytheas\pytheas\commun\zone.py:757` : commentaire qui cite encore `mobilier.json` ; fichier de la session des contacts.
3. `test_quai_monde.py:35` : nom d'un enregistrement absent du dépôt ; l'essai qui le lit est sauté.

## Perdu avec le mode par zone

`donnees_moteur --zone` contrôlait le nombre d'éclats d'un feu face à SIGGRP et le secteur grille d'un feu d'alignement.
La chaîne du monde ne les jouait déjà pas ; la recette ne relit que la durée de la séquence, les attributs et les secteurs.
La règle Mo(A), elle, est passée dans `donnees_moteur --monde --controle`.

## Défaut trouvé, antérieur, non corrigé

`verifier_monde_reseau.gd` sort en ÉCHEC sur `manche`, à l'identique avec le code de 88677af : trois marques non posées
(ANT-BCNSPP-0006 et 0008 « sans cote ni support à modèle », BSOL-TOPMAR-0088 « modèle flottant_feu sans nœud ») et 691
feux sans aucun échantillon écouté.

## Preuves

| Contrôle | Résultat |
|---|---|
| Recette d'avant et d'après, maître par maître, sur le monde 618882b42f09 (lecture seule) | le_havre, port_2000, havre_bassins, seine_aval, antifer, seine_estuaire, base_wight : 14 contrôles chacun, mêmes états (tous OK), mêmes écarts ; seul le libellé de l'habillage change. base : 2 contrôles, identiques. Ce contrôle a trouvé une erreur du retrait (`banque` non défini au contrôle du balisage), corrigée |
| Preuve | les 27 défauts se préparent ; leur détection n'est pas rejouée |
| `donnees_moteur --monde --controle` sur une copie du monde | contrôles passés, dossier identique octet pour octet |
| `construire_blender.py`, deux tuiles de port_2000 | six `.glb` aux octets de la référence, 16 vues rendues |
| `verifier_tuiles_monde.gd` sur `manche` | conforme avant et après : 362 tuiles sur 362, 189 placements sur 189 |
| `verifier_monde_reseau.gd` contre un vrai serveur | position, tuiles et placements conformes ; échec antérieur du balisage et des feux (ci-dessus) |
| Serveur réel 5 s, `manche_eflexer_maquette`, `_darse`, `_eure` | `PRET`, code 0 |
| Essais de `outils\monde_recette\test_*.py`, joués sans pytest (absent de cet environnement) | 24 passés, et `test_plans_eau` « ok » |
| `outils\monde_socle\test_base_tuile.py` | non jouable ici : MNT de base non versionnés ; outil non touché |
| Suite de Pytheas | **non concluante** : arrêtée le 16/12/2026 vers 17 h 13 à la demande de l'orchestrateur, à environ 133 essais sur 2886 (5 %) en 3 h ; 86 passés, 9 xfail, aucun échec lisible ; 38 résultats illisibles (octets nuls dans la sortie) |

## À rejouer par l'orchestrateur

- À la prochaine chaîne : `paquet --monde --controle` (seul outil touché non exécuté), recette et preuve complètes. Aucun
  octet du monde n'est attendu différent.
- `_SIMU_ESSAI\...\bibliotheque\scenarios` garde les anciens `port_2000_eflexer_*.toml` (la reconstruction n'efface pas) : à
  retirer à la main.
- `CLAUDE.md`, « Jalon en cours », nomme encore les deux zones supprimées.

## Occurrences restantes de `le_havre` et `port_2000`

Maîtres, fiches, banque, registre et outils de `monde_production` ; contenu de `monde\manche` ; consignes qui parlent des
maîtres ; commentaire de `test_quai_monde.py:281` (maîtres). Hors de ce champ : `CHANGELOG.md`, `CLAUDE.md`, journaux et
tâches de `.claude`, sessions de `docs\essai_etdel`, et le nom d'enregistrement de `test_quai_monde.py:35`.

## État pour une reprise

- Fait et commité : tout le mandat. Prouvé par les contrôles ciblés du tableau ; la suite complète n'a pas de verdict.
- En cours : rien, aucun processus.
- Suite complète : jouée une seule fois par l'orchestrateur sur le `main` final, depuis `Pytheas` :
  `.venv\Scripts\python.exe -m pytest -q -rsx` (référence d'avant : 2872 passés, 1 sauté, 13 xfail).

## Références

Documents utilisés : `CLAUDE.md` ; `docs\30_monde.md` (§ 7.5, § 7.8.1, § 7.10.1, § 7.12.1, § 7.16, question 35) ;
journaux `fusion_monde_chaine.md`, `monde_outils_tuile.md`, `monde_fusion_hurd.md`, `monde_canal_tancarville.md` ; tâche
`monde_seine_aval_gel4_3d.md`.

Documents utiles : `docs\90_organisation.md` ; `REPRISE.md`.
