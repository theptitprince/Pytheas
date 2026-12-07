<!-- ETDEL © 2026 — tâche : vitesse longitudinale surface au flux vérité, flèche de la tout-en-un -->
# Vitesse longitudinale surface au flux `etat` (décision d'ETDEL, 17/11/2026)

**But** : sur le conning de la tout-en-un (flux vérité), la case VITESSE SURFACE porte la flèche ▲ ▼ comme la case FOND. Le flux `etat` ne porte aujourd'hui que la norme `vitesse_surface`. On y ajoute un champ **facultatif** `u_eau` (m/s, vitesse longitudinale relative à l'eau u_r, signée, > 0 en avant ; même nom que la mesure du loch). Version du protocole inchangée ; exemples du protocole non touchés (champ facultatif).

## Copies de travail (ne rien toucher ailleurs, ni `main`, ni `_SIMU_ESSAI`)
- Pytheas : `D:\CLAUDE_CODE\_SIMU\chantiers\conning` (branche `chantier/conning`, depuis `main`).
- Phileas : `D:\CLAUDE_CODE\_SIMU\chantiers\conning_phileas` (branche `chantier/conning`, b9cd676).

## Pytheas (plus petit changement)
- `pytheas/serveur/publication.py` : `_vitesse_surface` (l. 660) calcule déjà (u_r, v_r) ; en tirer u_r sans dupliquer le calcul du courant (par ex. une fonction `_vitesse_relative` qui rend (u_r, v_r), `_vitesse_surface` en donne la norme ; garder la signature de `_vitesse_surface`, appelée par `banc_essais/essais_j5.py`). Publier `"u_eau": _fini(u_r)` dans l'entrée du navire du message `etat` (vers l. 465) seulement. Pas dans le message `monde` ni ailleurs.
- `pytheas/commun/protocole.py` : `u_eau` facultatif, nombre ou null, dans la description du navire de `etat` (voir comment `vitesse_surface` est déclaré, l. 1486 et 1600, et comment un champ facultatif sans défaut l'est déjà).
- `pytheas/commun/PROTOCOLE_RESEAU.md` : une ligne au tableau, après `vitesse_surface` (l. 1635) : « u_eau | nombre ou null | facultatif | m/s, vitesse longitudinale relative à l'eau (u_r), > 0 en avant ».
- Un test court dans `tests\serveur\` (non suivi par git, le dire au rapport) : navire culant sans courant → `u_eau` < 0 et |u_eau| = `vitesse_surface` si v = 0 ; ou compléter un test existant de `message_etat`.
- Contrôle : `.venv\Scripts\python.exe -m pytest -m "not lent" -q -p no:cacheprovider` depuis la copie, avec `PYTHONPATH` fixé à la copie ; vérifier `pytheas.__file__` (piège : le `.venv` résout vers `main`). Jamais `python` ni `py` nus.

## Phileas
- `reseau/protocole.gd` : `EtatNavire.u_eau()` rend la mesure du loch si elle existe, sinon le champ `u_eau` de l'état vérité, sinon NAN. Lire le champ là où `etat` est décodé (vers l. 4085-4127), sans le rendre obligatoire.
- Rien d'autre : `conning.gd` et `onglet_conduite.gd` appellent déjà `u_eau()`.
- Compléter `tests/essai_fleche.gd` (ignoré par git) : cas « vérité culant » → surface ▼. `godot --headless --path . -s res://tests/essai_fleche.gd`.

## Règles
- Règle 4 : la cabine (flux instruments) ne lit jamais ce champ ; elle n'a que la mesure du loch. Ne rien changer au flux instruments.
- En-têtes ETDEL gardés ; identifiants en français sans accents ; aucun commit (l'agent principal commite) ; pas de `git stash`.
- Rapport court dans `.claude\taches\journal\conning_u_eau_verite.md` : fichiers et lignes touchés, résultat des contrôles, ce qui n'a pas été vérifié, références en fin.

## Références
Utilisés : `.claude\taches\journal\conning_fleche_marche_arriere.md` ; `docs/00_cadre.md` § 4.7 ; `docs/10_physique.md` § 5.2. Utiles : `pytheas/commun/PROTOCOLE_RESEAU.md` (message `etat`) ; `docs/50_postes.md` § 11.1.
