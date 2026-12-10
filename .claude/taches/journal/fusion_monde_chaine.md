<!-- ETDEL © 2026 — journal de la passe de mesure de la chaîne du monde manche, tâche fusion_monde, point 4 -->
# fusion_monde, passe de mesure de la chaîne (08/12/2026)

## État pour une reprise
- **10/12, 15 h 30** : passe du 10/12 finie (tableau plus bas), recette NON CONFORME, 2 échecs ; options dans
  `fusion_monde.md` (« État pour une reprise »). Ce qui suit (08/12) est historique.
- `paquet.json` (écrit à 14 h 17) porte « recette … : CONFORME » : `paquet.py:256` lit `build\recette\manche\rapport.md`
  tel qu'il était avant la recette du jour (celle de E). Le verdict d'un `paquet.json` n'est donc juste que si la recette
  a tourné avant lui sur le même monde ; à refaire à la prochaine passe (une ligne, sans relance aujourd'hui).
- **Arrêt à l'étape 5, `paquet --monde --controle` (19 h 31, code 1)** : `SystemExit` « maîtres sans table [mentions] :
  seine_aval » (`paquet.py:194`, `mentions_monde`). `config\zones\seine_aval.toml` n'a pas de table `[mentions]` (seule
  des maîtres de `config\monde.toml` ; elle manque aussi à 8 fiches hors du monde). Remède (agent monde_s57) : y poser
  `[mentions]` avec `registre` (jeux du registre entrés au maître : `ign_bd_ortho_seine_aval_pj`,
  `ign_lidar_hd_seine_aval_{maitre,bati,pylone}`, `shom_raster_marine_seine_aval_5m` et ceux d'OSM, SHOM…, sur le
  modèle de `seine_estuaire.toml:313`). Rien ne tourne, verrou retiré.
- Reprise : refaire l'étape 5 (≈ 13 min) puis 6 et 7 ; étapes 1 à 4 acquises. **`build\monde` est incohérent** tant que
  l'étape 5 n'a pas fini : `ecdis\ENC_ROOT` (44 cellules et `CATALOG.031`) réécrit à 19 h 21–19 h 31, `paquet.json` et
  `mentions.md` encore ceux de E (02/12), `manifeste.json` (7c1e51f1…, version 9a3ec5b2f88e) écrit à l'étape 4.
- Étape 3 relancée à 18 h 30 sur f067749 (chemin de Blender pris à `PRINCIPAL`) et 1248e5d (`plans_eau.json` commité).
- Premier essai de l'étape 3 (17 h 35, code 1), cause d'outillage, pas de contrôle :
- Cause : `FileNotFoundError: [WinError 2]` au lancement de Blender (`monde.py:501`, `construire`), après « sources
  préparées en 260 s ; 1 598 pièces à construire, doublons aucun ; 435 tuiles à construire ». `generer.py:104` (et
  `banque_balisage.py:66`) prend `SIMU / "outils" / "blender"`, où `SIMU = RACINE.parents[1]` est le **chantier**
  (`chantiers\fusion_monde`), qui n'a pas de dossier `outils` (`chantier.py` ne lie que les `.venv`, `enregistrements` et
  `config_locale.toml`). Blender 5.1.2 est dans `D:\CLAUDE_CODE\_SIMU\outils\blender`. Remède à faire par l'agent
  monde_3d : `PRINCIPAL` (`outils\chemins.py:20`, déjà fait pour `CAPTURES` et `SOURCES`) au lieu de `SIMU` dans ces deux
  constantes. Pas de jonction posée à la main dans le chantier : `chantier.py retirer` ne la connaîtrait pas.
- Effet de bord de l'étape 2 (sortie de la chaîne, non commitée) : `maree\plans_eau.json` réécrit, `masques[0].contour`
  aux mêmes 611 sommets, anneau commencé à un autre sommet (603 816,31 / 470 857,41) ; mêmes octets aux deux passes du
  contrôle. À commiter ou non par l'orchestrateur ; l'outil des octets a la classe « plans_eau.json si maree/plans_eau.json
  a changé depuis --toml-avant ».
- Commandes, depuis `Pytheas\monde_production`, chacune avec `SIMU_SOURCES=D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU\sources_monde`
  et `PYTHONPATH=D:\CLAUDE_CODE\_SIMU\chantiers\fusion_monde\Pytheas`, par `.venv\Scripts\python.exe -m` :
  1. `outils.monde_3d.grilles --controle`
  2. `outils.monde_socle.maree_cours_eau --controle`
  3. `outils.monde_3d.monde`
  4. `outils.monde_3d.donnees_moteur --monde --controle`
  5. `outils.monde_s57.paquet --monde --controle`
  6. `outils.monde_recette.recette --monde`
  7. `outils.monde_recette.octets --build-avant build\sauvegardes\E_0fc43c5735c4 --build-apres build --toml-avant f3079be --zones seine_aval,base_poole,base_southampton,base_solent`
- Ne refaire que les étapes sans empreinte ci-dessous. Pas de preuve ce soir, pas de copie figée (chaîne non conforme attendue).

- **09/12** : l'arrêt sur XX3SEINE est expliqué (`fusion_monde_editions.md`), et les deux remèdes d'ETDEL (bouées,
  Antifer) sont appliqués. La chaîne n'a pas été relancée le 09/12. Reprise : la passe des éditions, puis les étapes 1
  et 3 à 7 (voir « État pour une reprise » de `fusion_monde.md`).

## Étapes
| # | Étape | Fin | Durée | Verdict | Empreinte |
|---|---|---|---|---|---|
| 1 | `grilles --controle` | 17 h 24 | 2 min 41 s | passé (code 0) | grilles de 15 : 232 écrites, 20 non écrites (aucune maille sans source) ; 13 : 62 ; 11 : 115 ; 9 : 26 ; contrôles : contours égaux au MNT maître au bit près (6 maîtres dont seine_aval 211 810 mailles), toile 194 291 mailles toutes en mer de la base, chaque maille à une seule tuile à chaque niveau, 2 000 mailles tirées par niveau égales au bit, fonds_25 de 24 tuiles de 9 aux mêmes SHA |
| 2 | `maree_cours_eau --controle` | 17 h 27 | 2 min 47 s | passé (« Contrôles passés », code 0) | PM95 aux nœuds face à `maree/PM95.f32` −0,17 à −0,00 m ; écluses et bief à courant nul ; images dans `_SIMU\captures\maree_seine` |
| 3 | `monde` | 17 h 35 | 7 min 56 s | **arrêt, code 1** (Blender introuvable, voir plus haut) | aucune écriture dans `build\monde` |
| 3 | `monde` (relance) | 19 h 17 | 46 min 46 s (sources 243,5 s, Blender 1 784 s pour 362 tuiles, en tout 2 804 s) | passé (code 0) | 435 tuiles à l'index ; 1 598 pièces, doublons aucun, 0 hors des tuiles écrites ; placements 258 ; bâti construit : antifer 763, le_havre 24 864, port_2000 7 280, seine_aval 4 531 (47 hors des tuiles écrites), seine_estuaire 4 801 ; remarquables 221 fichiers (103 de bâti) ; `manifeste.json` pas réécrit par cette étape |
| 4 | `donnees_moteur --monde --controle` | 19 h 18 | 1 min 08 s | passé (code 0, deux passes aux mêmes octets) | balisage.json 2 464 objets, 37 modèles ; obstacles.json 38 ; 2 627 objets des maîtres et fenêtres moins 125 doublons ; maree/ et plans_eau.json aux octets du dépôt ; manifeste 1 753 fichiers, 954 257 755 octets, **version 9a3ec5b2f88e** (avant paquet) |
| 5 | `paquet --monde --controle` | 19 h 31 | 13 min 14 s | **arrêt, code 1** (mentions de seine_aval, voir plus haut) | 44 cellules écrites, contrôles par cellule tous « ok » (GDAL, M_COVR, FOID, écart maître ↔ cellule ≤ 5 cm) ; éditions face à E (`paquet.json` de E, sortie de l'étape) : 40 cellules à la même édition, 4 neuves en édition 1 (XX3POOLE base_poole, XX3SOUTH base_southampton, XX5RADPJ et XX4RPAPP seine_aval), aucune disparue ; `paquet.json` non écrit |
| 5 | `paquet --monde --controle` (relance après la table `[mentions]` de seine_aval, ec98efd) | 19 h 34 à 20 h 00 | 26 min | **arrêt, code 1** : mentions passées, 44 cellules et contrôles « ok », « deux passes, mêmes octets » ok, puis `AssertionError: XX3SEINE.000 : champ SG2D différent hors des FIDN` (`paquet.py:177`, `_comparer_a_l_edition`, cellule de seine_estuaire comparée à `build\enc\ENC_ROOT`) | cause non analysée (non contournée) ; fichiers de `build\monde` écrits par ce lancement, version 188a48ba71a3 non retenue (chaîne non conforme) ; sortie : scratchpad `paquet5.txt` |

### Passe du 10/12/2026 (après la passe des éditions, d9c87e5)
Sorties : scratchpad `chaine_10_12\`.

| # | Étape | Fin | Durée | Verdict | Empreinte |
|---|---|---|---|---|---|
| 0 | éditions : 20 fiches à l'édition suivante (d9c87e5), `exporteur --zone` des 41 maîtres à `[s57]`, deux passes | 13 h 00 env. | 18 min par passe | passé : 24 cellules EDTN E + 1, ISDT 20261210 ; 16 aux octets de E (14 rejouées par `cmp` par l'orchestrateur) ; 4 neuves en 1 ; aucune disparue | `build\enc\ENC_ROOT` 45 fichiers, empreinte e8787b24…c25b aux deux passes (`fusion_monde_editions_passe.md`) |
| 1 | `grilles --controle` | 11 h 39 | 3 min 05 s | **arrêt, code 1** : `fonds_25 change` (`grilles.py:666`, compare à la sortie précédente) | cause : face à E, fonds_25 de toutes les tuiles de 9 aux mêmes octets sauf 9/253/171 et 9/253/172 (neuves), écrites le 08/12 avec les MNT de Poole et Southampton d'avant les bouées (d568b9b) : changement voulu ; relancé sans rien changer |
| 1 | `grilles --controle` (relance) | 13 h 00 | 2 min 41 s | passé (code 0) | 15 : 232 écrites, 20 non écrites ; 13 : 62 ; 11 : 115 ; 9 : 26 ; deux passes aux mêmes SHA sur 435 tuiles ; fonds_25 de 26 tuiles de 9 aux mêmes SHA ; contours égaux au MNT maître au bit près (6 maîtres) ; toile 194 291 nœuds de 15, tous en mer de la base ; fonds_25 104 403 134 mailles (36 fenêtres) égales au MNT |
| 2 | `maree_cours_eau --controle` | — | — | sauté : aucune entrée changée depuis la passe du 08/12 (étape 2 acquise) | — |
| 3 | `monde` (entier) | 13 h 48 | 47 min 23 s (Blender 1 810 s pour 362 tuiles, en tout 2 841 s) | passé (code 0) | 435 tuiles à l'index ; 1 598 pièces, doublons aucun, 0 hors des tuiles écrites ; placements 258 ; bâti : antifer 763, le_havre 24 864, port_2000 7 280, seine_aval 4 531 (47 hors des tuiles écrites), seine_estuaire 4 801 ; remarquables 221 fichiers (103 de bâti) ; mêmes nombres que le 08/12 |
| 4 | `donnees_moteur --monde --controle` | 13 h 49 | 1 min 03 s | passé (code 0, deux passes aux mêmes octets) | balisage.json 2 464 objets, 37 modèles ; obstacles.json 38 ; 2 627 objets moins 125 doublons ; manifeste 1 757 fichiers, 956 457 077 octets, version 1deb916cfae7 (avant paquet) |
| 5 | `paquet --monde --controle` | 14 h 17 | 26 min 57 s | passé (code 0) | 44 cellules (24 à l'édition suivante du 20261210, 4 neuves en 1), raccords sans recouvrement, mentions 57 jeux de 42 maîtres, deux passes aux mêmes octets ; manifeste 1 757 fichiers, 956 455 927 octets ; **version 618882b42f09** ; `paquet.json` SHA-256 325be1b3…7aa26 |
| 6 | `recette --monde` | 15 h 10 | 53 min | **NON CONFORME** : 2 échecs sur 582 contrôles, 2 écarts (rapport `build\recette\manche`) | (a) base_seine_aval, « Fonds : grilles égales au MNT maître » : 961 041 mailles de 25 m dans le contour, 15 639 au niveau 15 (tuiles neuves de seine_aval), dont 6 027 différentes du MNT de la fenêtre, jusqu'à 18,30 m ; (b) seine_aval, « Bâti collé ↔ maître » : cuve RPJ-SILTNK-0244, sommet inscrit 15,91 m, construit 16,01 m (tolérance 5 cm). Tout le reste OK : bouées en eau partout (les 4 flotteurs de la PM95 ne sortent plus), carte ≤ fond partout, cellules, monde livré (version 618882b42f09). NON CONTROLE : cellule et carte des 4 fenêtres sans `[s57]` (base_auge, base_risle, base_saint_lo, base_douve), comme avant |
| 7 | `octets` (E → tête, zones seine_aval, base_poole, base_southampton, base_solent) | 15 h 15 | 1 min | code 1, « ARRET : 105 écart(s) hors classe » (rapport, rien d'écrit) | hors classe, tous de causes connues : 23 cellules de `build\enc` et 23 de `build\monde\ecdis` (passe des éditions), 18 GeoPackage de dérivés de 14 zones (`suivre_mnt`, remède d'Antifer), 38 fichiers de 19 tuiles de 15 neuves de seine_aval (16427–16434 / 11185–11190), 2 remarquables neufs (clocher de Quillebeuf, pylône de Radicatel), `balisage.json` 15 objets de base et base_seine_aval (doublons de RPJ, écartés par `donnees_moteur`). Classés : XX3SOLNT et `derives_u3` de base_solent, 4 cellules neuves, MNT neufs (tuiles 9/253/171-172, 11 et 13), coutures 9 et 11, `plans_eau.json`, globaux. Sortie : scratchpad `chaine_10_12\octets.txt` |

| 6b | recette : deux contrôles mis d'accord avec la règle écrite (6f79608) | 15 h 25 | — | fait, `test_fenetres_cuves` 7 essais passés ; rejoué sur le monde réel : 5 926 / 101 / 9 612 / 0 (contour fin / toile / au bit / fausses), cuve 0244 construite à 15,91 m | `recette.fonds_monde` (fenêtre de la base : contour d'un maître fin à son maître, différente en mer de la base au « Fonds du monde », le reste au bit près) ; cuve inscrite : face d'une mitoyenne écartée par `de_voisin` (règle de `trop_hautes`) |
| 7 | `octets` (relance, zones déclarées : les 4 d'avant plus antifer, base, base_bessin, base_brighton, base_caen, base_dieppe, base_douvres, base_flandre, base_hague, base_large_dieppe, base_mers, base_opale, base_opale_sud, base_seine_aval, base_val_de_saire, base_wight, le_havre, port_2000, seine_estuaire) | 15 h 28 | 11 s | code 1, « ARRET : 40 écart(s) hors classe » | les 65 nouvellement classés sont exactement les attribués (23 cellules ecdis et 23 copies de `build\enc`, 18 dérivés, `balisage.json`), aucun autre écart reclassé (diff des deux sorties). Restent hors classe, sans classe dans l'outil : 38 fichiers `altitude.*` de 19 tuiles de 15 (16427–16434 / 11185–11190) listées dans `config/monde.toml` dès f3079be mais non écrites alors (aucune maille), écrites depuis le MNT de seine_aval (règle « tuile neuve déjà listée » = hors liste) ; 2 remarquables neufs `clocher_quillebeuf.glb`, `pylone_radicatel.glb`, copies d'une source de `banque/remarquables` inchangée depuis f3079be (blobs 08c1d282, ba7c49b3), posées par seine_aval entré au monde. Outil non modifié |
| 6c | `recette --monde` (rejouée, monde 618882b42f09 inchangé : manifeste 210e39c1…2238 avant et après) | 16 h 21 | 53 min | **CONFORME** : 574 OK, 0 échec sur 582, 8 non contrôlés (cellule et carte de base_auge, base_risle, base_saint_lo, base_douve, sans `[s57]`) | base_seine_aval, fenêtre : 15 639 au niveau 15 = 5 926 dans le contour d'un maître fin (jugées par seine_aval : 211 810 mailles égales au bit) + 101 en mer de la base (« Fonds du monde » : 194 290 sur la toile au 15, OK) + 9 612 au bit, 0 non ; seine_aval bâti : 103 cuves fixes, 19 flottantes, 0 face plus haute d'aucun voisin. `paquet.json` relu : recette « CONFORME » d'une recette antérieure (périmé, voir étape 5b) |
| 5b | `paquet --monde --controle` rejoué après la recette (ordre de la procédure : `paquet` recopie le verdict de `build\recette\manche\rapport.md` présent ; `paquet.json` hors manifeste) | 16 h 49 | 27 min | passé (code 0, deux passes aux mêmes octets) | version **618882b42f09** inchangée, manifeste 210e39c1…2238 inchangé ; `paquet.json` aux mêmes octets, SHA-256 325be1b3…7aa26 : le verdict périmé avait le même texte (« Recette croisée — monde manche : CONFORME ») ; il porte désormais celui de la recette de cette version |
| 7b | `octets` (même commande que 7), après deux classes ajoutées à `octets.py` (décision de la session principale : rien d'admis à la main) | 19 h 10 | 11 s | **passé, code 0** : « ADMIS : 257 écart(s), tous classés » | classes : « tuile listee (zone nommee) » (altitude.* d'une tuile de 15 neuve déjà listée à `--toml-avant`, qui recoupe l'emprise d'une zone nommée) : 38 fichiers ; « remarquable pose par une zone nommee » (remarquable neuf non bati_ aux octets de sa source de `banque/remarquables` inchangée, nommé par un placement neuf de l'index dont l'identifiant porte le code d'une zone nommée) : 2 fichiers. Diff avec la sortie de l'étape 7 : ces 40 lignes seules. `test_octets` passé (2 essais neufs, cas admis et arrêt) |
| 8 | `preuve --monde` | 18 h 38 | 1 h 49 | **FAITE** (code 0) : 27 défauts relevés sur 27, chacun par son contrôle | sortie scratchpad `chaine_10_12\preuve.txt` |
| 9 | copie figée de `build\monde`, `build\derives`, `build\enc` → `build\sauvegardes\618882b42f09\` (même disposition que `E_0fc43c5735c4`) | 18 h 45 | 2 min | faite | 1 850 fichiers, SHA-256 tous égaux à `build` (relevé `octets.releve`) ; manifeste 210e39c1…2238, `paquet.json` 325be1b3…7aa26 |

## Références
- Documents utilisés : `.claude\taches\fusion_monde.md` (point 4) ; journal `fusion_monde.md` (§ 2) ; `docs\30_monde.md` (§ 7.8.1, § 7.10, § 7.12.1) ; `.claude\taches\reprise_E_02_12.md`.
- Documents utiles : `outils\monde_s57\paquet.py` (docstring) ; `outils\monde_recette\octets.py` (docstring, classes).
