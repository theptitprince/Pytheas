<!-- ETDEL © 2026 — liste du ménage des chantiers au 30/11/2026 -->
# Ménage des chantiers au 30/11/2026 (partie D de `recette_cd.md` mise à jour)

Lecture seule partout, sauf ce journal ; `recette_cd.md` n'est pas modifié (il garde l'état du 28/11). Aucun `retirer` lancé. Relevé du 30/11/2026 vers 9 h 30 : Pytheas `main` = 8dad577 (0.29.0, 29/11 19 h 47), Phileas `main` = 2578e83, Monde `main` = b19908a. 88 dossiers dans `chantiers\` (84 au début du relevé, 5 apparus pendant, voir « en service »). Scripts de relevé au scratchpad, hors dépôt.

## Méthode
- Dépôt et branche : fichier `.git` du dossier. Fusion : `git merge-base --is-ancestor HEAD main` ; sinon `git cherry main <branche>`. Non commités : `git status --short`. Ignorés perdus : même règle que `_ignores_a_perdre` de `chantier.py` (fichiers ignorés qui ne sont ni jonction, ni lien physique, ni cache `__pycache__ .pytest_cache build dist .godot`).
- `tests\` : chaque fichier comparé en octets à `Pytheas\tests` ; aucun fichier de chantier n'est plus récent que celui de `main` quand il diffère (mtime), donc les « différents » sont des versions plus anciennes, sans valeur.
- `monde\<zone>\` : comparaison fichier par fichier (hachage) à `Pytheas\monde\<zone>`. Aucun lien physique dans ces copies (nlink > 1 : 0 octet), donc la place est réellement récupérée.

## 1. Retirable tout de suite (fusionné, rien de non commité, aucun ignoré à perdre)
`chantier.py retirer` passe tel quel. Branche conservée.
- **Phileas** (15) : `bateau_feu_phileas`, `configurateur_phileas`, `defauts_instructeur_phileas`, `defauts_phileas`, `feux_jour_phileas`, `feux_sans_portee_phileas`, `instructeur_phileas`, `maree_etat_phileas`, `maree_reglage_phileas`, `portes_pave_phileas`, `portes_phileas`, `pyramide_phileas`, `reprise_arret_phileas`, `trafic_fluide_phileas`, `triangulation_phileas`.
- **Pytheas** (6) : `consoles`, `consoles_faces`, `docs_fusion`, `portes_banc`, `plages` (cherry « + » : son commit 3083055 est reporté en a3ec2a5, dans `main`, même diff de 16 fichiers ; cherry ne le voit pas à cause de l'adaptation du conflit), `version_0_29`.
- **Phileas** `version_0_29_phileas` : même cas que `version_0_29` (0.29.0 posée le 29/11), retirable si cette session est close.
- Place : quasi nulle (rien d'ignoré) ; seuls les arbres suivis sont libérés (non mesurés).

## 2. Retirable après sauvegarde de …
| Chantier | À sauver ou à vider avant | Détail |
|---|---|---|
| `chalutier` (Pytheas, +0/5 : les 5 commits sont reportés dans `main`) | rien d'utile | 2 fichiers d'import de modèle (`navires\`, 16 Mo), régénérables par `importer_modele` |
| `chalutier_phileas` (cherry : 5f06303 reporté) | 3 scripts d'essai : `tests\essai_gabarit_peche.gd`, `essai_modele_tiers.gd`, `essai_pas_regime.gd` | absents de `Phileas\tests` (qui n'a que `coherence_navires3d.gd`) |
| `conning_phileas` | `tests\essai_fleche.gd` | idem, unique |
| `penche_phileas` | `tests\essai_penche.gd` | idem, unique |
| `geo_monde` | `pytheas\banc_essais\scenarios\antifer_eflexer_maquette.toml` (non suivi) | **toujours absent de `main`** : seule copie. Les 3 fichiers modifiés (visibilité 50 milles) sont déjà dans `main` : à jeter. Copies `monde\antifer`, `monde\essai_monde` (17 Mo) : anciennes zones d'avant la pyramide, sans valeur |
| `maree_j12` | `essais_j12\` (28 f, rapports avant/après du retrait J12, 6 `serveur.log`) | unique, non suivi ; `Pytheas\enregistrements\rapports` n'en reprend pas |
| `quatre_temps` | `tests\releve_quatre_temps.py`, `sortie_p1.md`, `sortie_p2.md` | relevés ponctuels ; `enregistrements\rapports\banc_quatre_temps` existe |
| `deux_temps` | `tests\releve_deux_temps.py` | idem, `banc_deux_temps` existe |
| `pyramide` | rien d'unique | `manche_chalutier_maquette.toml` est maintenant dans `main` (identique octet pour octet) ; `banc_pyr.log`, `pytest_pyr.log` : sorties |
| `bateau_feu` | rien d'unique | `tests\test_bateau_feu.py` existe dans `Pytheas\tests\capteurs\` (version plus récente). `monde\manche_avant` (881 Mo, hors `main`, hachage propre) : copie d'un ancien monde, à jeter si ETDEL n'en veut pas ; `monde\manche` (957 Mo) : ancienne version |
| `monde_phileas` | rien | 6 `.glsl.import` modifiés = fins de ligne seulement : `git checkout` des 6 fichiers, puis retrait |
| `reprise_arret` | rien | `tests\` plus ancien que `main` (dont `test_reprise_ecran.py`, `test_route_arret.py`, mtimes du 27/11 matin contre 16 h) |
| copies `monde\manche` seules, tests anciens ou identiques (aucun fichier absent de `main`) | vider `monde\` et `tests\` | `abri_mer` (551 Mo), `alerte_echouage` (919), `defauts_instructeur` (1008), `maree_etat` (919), `maree_monde` (441 ; + `essais_maree` 31), `maree_reglage` (502 ; + `essais_maree` 62), `portes_raccord` (917), `quai_fond` (1008) |
| `tests\` seuls (1 à 3 Mo), rien d'absent de `main` | vider `tests\` | `conning`, `essai_limiteur`, `feux_jour`, `instructeur`, `limiteur_pas`, `palier`, `portes`, `quai_manche`, `quatre_temps_mak` |

Copies de `monde\manche` : quatre versions distinctes d'un monde plus ancien que `Pytheas\monde\manche` (empreintes 4e003e : `alerte_echouage`, `maree_etat` ; 5ba15a : `quai_fond`, `defauts_instructeur` ; autres tailles pour `abri_mer`, `maree_*`, `pyramide`, `bateau_feu`). Moitié des fichiers identiques à `main`, le reste est ancien : aucune n'est conforme au monde actuel, aucune n'a de valeur de sauvegarde. `le_havre` et `port_2000` (27 et 62 Mo) sont identiques à `Pytheas\monde`.

## 3. Monde (31 dossiers, dépôt `Monde`)
Aucune branche n'est dans `main` de Monde (b19908a ; avances de 40 à 245 commits). La branche reste après le retrait des dossiers, donc rien de commité n'est perdu ; **`chantier.py retirer` ne sait pas retirer un chantier Monde** (git est lancé depuis `Pytheas`, déduit du code, non essayé) : retrait à la main par `git worktree remove` depuis `Monde`, sur l'ordre d'ETDEL.
- **En service (activité du 30/11 entre 9 h 07 et 9 h 14 ; ne pas toucher)** : `balisage_base`, `bati_eau`, `comblage` (2 modifiés), `feu_fonds`, `fusion_seine`, `manche_angl_est`, `manche_angl_ouest_171` (3 modifiés), `octets_classes`, `portes_epaisseur`, `r64`. Dernier état de `3D` (29/11 19 h 10) : ligne principale du monde, à garder.
- **À garder** : `manche_angl_ouest_253` : 5 fichiers modifiés non commités (`config\zones\base_poole.toml` et 4 `mnt_maitre.tif` : `maitres\{havre_bassins,le_havre,port_2000,seine_estuaire}`), tête unique.
- **Retirables après sauvegarde** (propres, inactifs depuis le 15 au 28/11, branche gardée) : `amers_3d`, `antifer`, `base`, `havre_bassins`, `manche_angl_est_255`, `manche_angl_ouest`, `manche_ext_nord`, `manche_ext_sud`, `manche_large`, `manche_nord`, `manche_sud`, `maree_angleterre`, `maree_seine`, `portes_cles`, `quai_c`, `reservoirs`, `seine`, `seine_aval`. Les `maitres\*\mnt_maitre.tif` ignorés (17 à 32 par dossier, 0,5 à 22 Mo) sont des rasters dérivés, régénérables par script depuis `Monde\sources` (56 Go, intact) ; `Monde\maitres` est vide : les copies des chantiers sont les seules présentes. Le jeu de `3D` couvre ceux des dossiers de la Manche (21 à 28 tailles identiques sur 22 à 28). **À sauver d'abord** les 7 rasters qui n'existent que dans les branches Angleterre : `base_brighton`, `base_douvres`, `base_hastings`, `base_large_hurd`, `base_solent`, `base_wight`, `base_poole` (≈ 100 Mo), dans `manche_angl_est`, `_255`, `manche_angl_ouest`, `_171`, `_253`, `fusion_seine`, `reservoirs`, `seine_aval`, `balisage_base`. Ancêtre ou non de `3D` : non revérifié (la requête a dépassé le délai).
- `fusion_seine\monde_D` (883 Mo) : copie d'un monde, hors `main`, propre à ce dossier (en service : ne pas toucher sans la session).

## 4. En service ou trop récents (ne pas retirer)
`recette`, `recette_phileas` (voir 5), `construire_livraison`, `journaux_monde` (commits du 30/11 9 h 06 ; `tests\test_journaux_monde.py` unique par chemin, déjà dans `Pytheas\tests\serveur`), `boucle_retard`, `boucle_retard_phileas`, `contour_tableau`, `largeurs_publiees` (créés vers 9 h 06 à 9 h 08, au tip de `main`), `portes_epaisseur` (Monde, 9 h 08). Pas de fichier non commité ni de fichier unique chez eux.
- `contour_tableau\monde\manche` (1076 Mo) est identique à `Pytheas\monde\manche` : sans valeur propre, mais la session s'en sert peut-être.

## 5. Copies de `monde\` dans les chantiers : `recette`
- `recette\monde\manche` (1073 Mo) : identique à `Pytheas\monde\manche` (empreinte 371de5215c) : sans valeur.
- `recette\monde\manche_D` (1073 Mo) : **identique** à `manche` (même empreinte) : doublon complet, sans valeur.
- `recette\monde\manche_ancien` (916 Mo) : version distincte (ce09ce86dd), ni celle de `Pytheas`, ni celles des autres chantiers : un ancien monde, hors `main` ; à jeter si ETDEL n'a pas besoin de cette version.
- `le_havre` (27) et `port_2000` (62) : identiques à `Pytheas\monde`.
- Place : `manche_D` + `manche_ancien` = 1989 Mo récupérables sans arrêter la session ; avec `manche` identique, 3062 Mo.

## 6. Place disque récupérable (fichiers ignorés ; arbres suivis des dossiers non mesurés en plus)
| Lot | Mo |
|---|---|
| Pytheas, §2 (monde, `tests\`, `essais_*`, imports) après sauvegarde | ≈ 9 300 |
| Monde, §3 retirables (rasters et `monde_D` exclu) | ≈ 3 700 |
| `recette`, doublons et ancien (§5) sans toucher à la session | ≈ 2 000 (3 060 avec `manche`) |
| `contour_tableau\monde\manche` (doublon de `main`, en service) | 1 076 |
| Phileas, §1 | ≈ 0 (arbres suivis) |
| Total relevé de fichiers ignorés | ≈ 19 500 (dont ≈ 4 300 en service) |

Soit ≈ 13 Go sans gêner une session en cours (9,3 + 3,7), ≈ 15 Go avec les doublons de `recette` (le total ignoré comprend `recette\monde\manche` à 1 073 Mo, identique à `main`).

## Non vérifié
- Hachage complet de `bateau_feu\monde\manche_avant`, ancêtre de chaque branche Monde par rapport à `3D` (requête interrompue) ; équivalence de `plages` déduite du diff identique, non par `cherry`.
- Ni `chantier.py liste` ni `retirer` lancés ; ni tests, ni banc, ni Phileas.
- Place des arbres suivis (non mesurée) ; tailles de `monde\` par somme de fichiers.
- `recette_cd.md` non modifié (consigne d'écriture unique).

## Références
**Documents utilisés** : `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` ; `.claude\taches\journal\recette_cd.md` (partie D et correction du 28/11) ; `D:\CLAUDE_CODE\_SIMU\chantier.py` (`_ignores_a_perdre`, `retirer`) ; dépôts git Pytheas, Phileas, Monde (`status`, `cherry`, `merge-base`, `worktree list`) ; `Pytheas\tests`, `Pytheas\monde`.
**Documents utiles** : `docs\90_organisation.md` ; `docs\30_monde.md` ; `LISEZMOI.md`.
