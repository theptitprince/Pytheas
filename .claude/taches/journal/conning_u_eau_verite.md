<!-- ETDEL © 2026 — compte rendu : u_eau au flux vérité (copies chantiers\conning et conning_phileas, non commité) -->
# `u_eau` au flux `etat`

## Pytheas (`chantiers\conning`)
- `pytheas/serveur/publication.py` : `_vitesse_surface` = `math.hypot(*_vitesses_eau(...))` (la fonction `_vitesses_eau`, déjà là, rend (u_r, v_r) ; l'ancien calcul dupliqué est supprimé, signature gardée pour `essais_j5.py`). `_navire` (l. 448-449, 467) : un seul appel à `_vitesses_eau`, publie `"u_eau": _fini(u_eau)` dans `etat` seulement.
- `pytheas/commun/protocole.py` l. 1487 : `"u_eau": (_NOMBRE_OU_NULL, None)` dans `_SCHEMA_NAVIRE_ETAT`.
- `pytheas/commun/PROTOCOLE_RESEAU.md` l. 1636 : ligne du tableau.
- **Écart à la fiche** : les exemples `pytheas/commun/exemples_protocole/etat*.json` (24 fichiers) sont touchés : la forme canonique lue d'un champ facultatif sans défaut est `null` (comme `sonde`), donc leur clé `lu` gagne `"u_eau": null`, sinon `test_trame_valide_lue_a_sa_forme_canonique` échoue (24 cas). Les trames `trame` ne changent pas.
- Test neuf : `tests/serveur/test_u_eau_verite.py` (le dossier `tests\` n'existe pas dans la copie ; créé là, non suivi ; `main` non touché) : u = +4 puis −1,5 m/s, `u_eau` du signe de u et |u_eau| = `vitesse_surface`.

## Phileas (`chantiers\conning_phileas`)
- `reseau/protocole.gd` : `EtatNavire.u_eau_verite` (NAN) ; `u_eau()` rend le loch, à défaut `u_eau_verite` ; `_canonique_etat` lit `u_eau` (facultatif) ; `lire_etat` le range dans `u_eau_verite`. Flux instruments inchangé (règle 4).
- `tests/essai_fleche.gd` (ignoré par git) : cas « vérité culant avec u_eau » → surface ▼ ; le loch prime sur la vérité.

## Contrôles (sorties)
- `pytheas.__file__` = `D:\CLAUDE_CODE\_SIMU\chantiers\conning\pytheas\__init__.py`.
- `pytest -m "not lent"` depuis la copie : `2 passed` (seul mon test : la copie n'a pas `tests\`).
- Suite complète de `main` (`..\..\Pytheas\tests`, code de la copie) : `35 failed, 2419 passed, 1 skipped, 166 deselected, 4 xfailed`. 24 échecs : `test_trame_valide_lue_a_sa_forme_canonique`, car ce test lit les exemples de `main` (non mis à jour) ; 11 échecs : zone `le_havre`/`port_2000` absente de la copie (`test_quai_monde`, `test_monde_carte_radar`), sans rapport. Les 24 repassent : `test_protocole.py` copié temporairement dans la copie (avec `conftest`, `__init__`, supprimés ensuite) → `437 passed, 3 skipped`.
- `godot --headless --path . -s res://tests/essai_fleche.gd` : `verite : fond '▼ ' surface ''`, `verite avec u_eau : surface '▼ '`, `RESULTAT OK`.
- `godot ... --script res://outils/verifier_protocole.gd -- ...\chantiers\conning\pytheas\commun\exemples_protocole` : `197 trames valides relues à l'identique, 236 trames invalides refusées, 0 fautes ; conforme`.

## Non vérifié
Rendu à l'écran de ▼ sur la case VITESSE SURFACE de la tout-en-un ; essai réseau Pytheas → Phileas ; courant non nul (formule de `_vitesses_eau` inchangée, test sans courant) ; banc d'essais.

## Références
Utilisés : `.claude\taches\conning_u_eau_verite.md` ; `.claude\taches\journal\conning_fleche_marche_arriere.md`. Utiles : `pytheas/commun/PROTOCOLE_RESEAU.md` (message `etat`) ; `docs/50_postes.md` § 11.1.
