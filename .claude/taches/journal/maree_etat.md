<!-- ETDEL © 2026 — journal de la tâche maree_etat : marée et visibilité locale du navire dans le flux etat, 28/11/2026 -->
# Marée et visibilité au navire dans le flux `etat`

## Commits
- Pytheas `chantiers\maree_etat`, branche `chantier/maree_etat` : **fb2ab0e** (sur 85ac885).
- Phileas `chantiers\maree_etat_phileas`, branche `chantier/maree_etat` : **754a405** (sur d4be821).

## Diff
- `pytheas/serveur/publication.py`, `message_etat` : chaque navire publié devient `{**navire, **champs_locaux_monde(exercice, instantane, navire)}` (même fonction et mêmes navires que `message_monde`, copies : les dicts partagés `navires_calcules` ne sont pas touchés).
- `pytheas/commun/protocole.py`, `_SCHEMA_NAVIRE_ETAT` : `maree` (nombre ou null, défaut null) et `visibilite` (`_ou_null(_visibilite)`, défaut null), comme `_SCHEMA_NAVIRE_MONDE`.
- Exemples : ajout valide `etat_maree.json` (maree 5,14, visibilite 1500), refus `invalides/etat_maree_chaine.json` (maree en chaîne) ; les `lu` des 26 trames `etat*` à navires, trames inchangées, ont gagné `maree` et `visibilite` à null (insertion seule, après `u_eau`).
- `PROTOCOLE_RESEAU.md` : ligne `maree, visibilite` du tableau des navires de `etat`, ligne 0.31.0 de l'historique, note des exemples 0.31.0, § environnement (la vue reçoit aussi ces champs par `etat` pour `tout_en_un`). Version du protocole inchangée.
- Phileas `reseau/protocole.gd` : canonique de l'`etat` (`nv["maree"]`, `nv["visibilite"]` par `nombre_ou_null_facultatif`, visibilité > 0 contrôlée comme dans `_canonique_monde`) ; `lire_etat` : `en.maree`, `en.visibilite` (NAN si null), à la forme de `lire_monde`. `passerelle_3d.gd` inchangé.

## Tests (non suivis, à recopier)
- Nouveau : `D:\CLAUDE_CODE\_SIMU\chantiers\maree_etat\tests\serveur\test_maree_etat.py` (2 tests : zone `manche` à PM, `maree` = 7,93 identique dans `etat` et `monde`, puis zone de brume de l'instructeur autour du navire, `visibilite` 500 identique ; zone `essai` : ni `maree` ni `visibilite`, puis `visibilite` seule avec la zone ; dicts partagés non modifiés ; trames relues par `lire_message`). Le test `manche` est sauté si `monde\manche` manque à la copie.
- Passés : `tests/serveur/test_maree_etat.py`, `test_portes_fermees_flux.py`, `test_u_eau_verite.py`, `test_puissance_pas_fixe.py`, `tests/noyau/test_protocole.py` (463 + 3 sautés : constantes croisées avec `chantiers\Phileas` absent), rejeu et déterminisme `tests/noyau/test_determinisme.py`, `tests/serveur/test_rejeu_journal_incomplet.py`, `test_sessions.py`, `tests/environnement/test_zones_instructeur.py`, `test_portes_protocole.py` (51). `pytheas.__file__` = la copie (venv lancé avec `-m` depuis sa racine ; attention : sans `-m` ni `PYTHONPATH=.`, le venv de la copie importe `_SIMU\Pytheas`).
- Phileas : `outils/verifier_protocole.gd` sur les exemples de la copie Pytheas : 209 valides relues à l'identique, 248 refusées, 0 faute (SORTIE 0).

## Compatibilité (scénario `manche_eflexer_maquette`, ports 47990/47991, Godot `--headless`, `tout_en_un --passerelle`, 40 s, arrêté par `timeout`)
| Poste | Serveur | Marée lue par la vue 3D | Erreurs |
|---|---|---|---|
| neuf (754a405) | neuf (fb2ab0e) | **7,93 m** | aucune SCRIPT ERROR |
| ancien (`recette_phileas`, d4be821) | neuf | 0,00 m (champ ignoré) | aucune |
| neuf | ancien (`recette`, cb018fc) | 0,00 m (champ absent) | aucune |
Seuls messages : avertissements de balisage ANT-BCNSPP-0006 et 0008 (préexistants) et fuites à la sortie forcée par `timeout`. Serveurs arrêtés par PID (26192/24428, 16292/23448), ports libres. Journaux : scratchpad `maree_etat\serveur_neuf.txt`, `neuf_neuf.txt`, `ancien_neuf.txt`, `neuf_ancien.txt`. Le serveur de la copie a écrit sa session dans `D:\CLAUDE_CODE\_SIMU\Pytheas\enregistrements\sessions\2026-11-28_145025_manche_eflexer_maquette` (chemin de configuration du serveur, non du chantier).

## Point 5 : autres trous `etat` contre `monde`
Aucun autre champ. Après cette tâche, `etat` porte tout ce que porte `monde` : en-tête (pas, heure, pause, exercice, declenche, partie/parties, environnement, soleil, lune, eclairage, portes_fermees) et, par navire, n, e, caps, u, v, r, gite, p, tangage, pilonnement, vitesse_surface, regimes, pas, feux, marques, maree, visibilite, pour les mêmes navires (`navires_publies_ou`). Côté Phileas, `lire_etat` remplit tous les champs de `EtatNavire` que remplit `lire_monde`. Seules différences : arrondis (`monde` à la précision d'affichage, `etat` en pleine précision) et cadence/découpage des datagrammes, sans effet sur la vue.

## Non vérifié
Rendu réel à l'écran (Godot `--headless`) ; brume locale dessinée par `tout_en_un` (lecture vérifiée par les exemples, pas par une vue) ; suite entière et banc (non lancés, consigne).

## Références
Utilisés : `.claude\taches\maree_etat.md`, `journal\recette_maree_vue.md`, `CLAUDE.md`, `pytheas\commun\PROTOCOLE_RESEAU.md`, `pytheas\serveur\publication.py`, `pytheas\commun\protocole.py`, `Phileas\reseau\protocole.gd`, `poste\passerelle_3d.gd`. Utiles : `docs/50_postes.md`, `tests\serveur\test_portes_fermees_flux.py`.
