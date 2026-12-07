<!-- ETDEL © 2026 — agent monde_s57 -->
# Raccord de base, antifer et seine dans `chantier/3D` (17/11/2026)

Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, branche `chantier/3D`, de adfc4a3 à e29a9b4. Départ : `banque/bati/palette.json` remis (`git checkout --`, seule modification, fins de ligne) ; rien d'autre de modifié. Aucun push, stash, rebase, reset ; tags : liste identique avant et après (28). Aucun outil de la chaîne lancé. Identité `theptitprince` par variables d'environnement ; aucune mention de l'outil ni de co-auteur.

## Fusions (`git merge --no-ff`)
1. **c1e6aa6** (parents adfc4a3, 7e75986) « raccord de chantier/base dans chantier/3D : zones de la base étendue (fiches, maîtres, 167 dalles RGE ALTI, exporteur à arêtes coupées et zone sans niveaux) ; aucun conflit ». Aucun conflit (`exporteur.py` fusionné seul).
2. **2919625** (parents c1e6aa6, 3541f3d) « raccord de chantier/antifer dans chantier/3D : zone d'Antifer (fiche, maître, navigation de l'étape 6, digue et cale au squelette, bande sans sonde à l'exporteur) ; conflits résolus : telecharger.py les deux côtés gardés (BASE puis ANTIFER), navigation.py pris en entier d'Antifer ». Conflits :
   - `outils/monde_socle/telecharger.py`, 1 bloc (l. 47-53) : trois lignes de marqueurs retirées, `COINS_BASE`/`BASE` puis `ANTIFER` gardés.
   - `outils/monde_s57/navigation.py`, 7 blocs : `git checkout --theirs` ; fichier identique octet pour octet à celui de `chantier/antifer`.
3. **e29a9b4** (parents 2919625, cb47aff) « raccord de chantier/seine dans chantier/3D : zone de l'estuaire de la Seine (…) ; conflits résolus : … ». Conflits :
   - `telecharger.py`, 2 blocs (l. 47-54 et 96-100) : les deux côtés gardés (`SEINE_ESTUAIRE` après `ANTIFER` ; `ign_bd_ortho_antifer` puis `ign_bd_ortho_seine_estuaire`).
   - `squelette.py`, docstring (l. 36-45) : les deux paragraphes réunis ; la phrase d'ouverture « objets marqués `ecart` avec le motif. » étant identique des deux côtés, elle n'est écrite qu'une fois, le paragraphe d'Antifer (`digue = true`) puis « Une correction qui désigne par `voie`… » de Seine à sa suite.
   - `squelette.py`, `ajouter` (l. 563-570) : condition d'Antifer `if "terre" in o:` et ligne de Seine `| ({"WATLEV": o["watlev"]} if "watlev" in o else {}))` ; `commun` et `x3d_hauteur` déjà fusionnés seuls (`if "terre" in o`).
   - `sources/registre.csv` : fusionné seul.

## Contrôles (après chaque fusion, Python de `Monde\.venv`)
- Marqueurs de conflit (`git grep` sur outils, maree, config, sources) : vide, trois fois.
- `python -I -m compileall -q outils maree` : passe, trois fois.
- Imports de tous les modules de `monde_s57`, `monde_socle`, `monde_3d`, `monde_recette` : tous passent sauf `monde_3d.banque_balisage_blender`, `banque_remarquables_blender`, `construire_blender` (module `bmesh`, propre à Blender) et `monde_recette.projet_qgis` (module `osgeo`, absent du venv) ; ces fichiers ne sont touchés par aucune des trois branches, l'échec est de l'environnement, pas du raccord.
- Registre : 62 lignes de données + 1 d'entête = 63 lignes de fichier (`wc -l` 63), aucune clé en double (« 63 attendues » compris comme lignes de fichier).
- `telecharger.py` : `PORT_2000`, `COINS_BASE`, `BASE`, `ANTIFER`, `SEINE_ESTUAIRE` présents une fois chacun ; l'import passe, donc l'assertion `len(COINS_BASE) == 167` tient.
- `navigation.py` = celui de `chantier/antifer` (`git diff --quiet` : identique).
- `squelette.py` : `git diff chantier/antifer HEAD` et `git diff chantier/seine HEAD` relus. Les lignes d'Antifer absentes du résultat sont la boucle des digues en ligne que Seine réécrit (`pieces`, `corrige(k)`, `WATLEV` ajouté aux clés de correction) ; celles de Seine absentes sont ses deux lignes remplacées par les variantes à garde d'Antifer (`bouts`, `np.nanargmin`, `min(..., default=nan)`), la condition `surface` devenue `"terre" in o`, et les phrases de docstring réunies. Rien de perdu d'un côté ni de l'autre.
- `git diff --stat adfc4a3 -- config/zones/le_havre.toml config/zones/port_2000.toml maitres/le_havre maitres/port_2000` : vide.

## Douteux, non vérifié
- Exécution de la chaîne non faite (consigne) : octets des cellules du Havre et de Port 2000 à comparer à l'édition 3 par l'orchestrateur.
- Interaction des deux digues (`digue = true` d'Antifer et digue en ligne `voie` de Seine) dans `squelette.dessiner` : fusionnée sans conflit sauf les deux blocs ci-dessus ; `jetees` ne vient que de voies OSM positives, donc les digues de rang négatif d'Antifer n'entrent pas dans la boucle de Seine, mais l'ensemble n'est pas rejoué.
- `maitres/base/.gitkeep` subsiste à côté de `maitre.gpkg` (inutile, laissé).

## Références
Documents utilisés : `.claude\taches\monde_raccord.md` ; `.claude\taches\journal\monde_raccord_inventaire.md` ; `.claude\agents\monde_s57.md` ; `CLAUDE.md`.
Documents utiles : `docs\90_organisation.md` § 14.3 et 14.5 ; `docs\30_monde.md` (§ 7.5, procédure du monde).
