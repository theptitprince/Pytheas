<!-- ETDEL © 2026 — tâche : Nord vrai en haut sur l'ECDIS et la carte du poste instructeur, par rotation de la convergence γ au centre de la vue -->
Tu tournes sans personne pour te répondre. Décision d'ETDEL (30/11/2026) : la Mercator directe est abandonnée ; le Nord vrai est mis en haut par rotation de l'affichage de la convergence γ du Lambert Manche au centre de la vue (consignes : `docs\50_postes.md`, `CLAUDE.md`, à lire). Chiffrage : `journal\nord_vrai_chiffrage.md` (à lire en entier).

Copie Phileas : `D:\CLAUDE_CODE\_SIMU\chantiers\nord_vrai_phileas` (branche `chantier/nord_vrai`, partie de `main` 2578e83, importée). Serveur pour les essais (lecture seule) : Pytheas `D:\CLAUDE_CODE\_SIMU\chantiers\recette` (`main` 8dad577, monde `manche` distribué f31e776bc272 dans `monde\manche`), `.venv\Scripts\python.exe -m pytheas.serveur …` depuis sa racine, ports 47993/47994, `--enregistrements` dans ton scratchpad, arrêt par PID ; aucun serveur sur 47300-47302 (ETDEL essaie peut-être). Godot : `C:\Users\Etienne\AppData\Local\Programs\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64_console.exe`, fenêtres hors écran (`--position -6000,-6000`), pilote `--script` hors dépôt (méthode : `journal\clic_glisse_navires.md`, `journal\recette_monde_final_g2.md`). Aucune boîte du pare-feu. Captures côte à côte dans `D:\CLAUDE_CODE\_SIMU\captures\nord_vrai\`. Pas de `git stash`.

## Exigences (orchestrateur général)
- **Une seule fonction** donne la rotation d'affichage = γ au centre de la vue (arrondi à 0,05°, mis à jour au changement de palier), écrite une fois (dans `socle\` : `geo.gd` ou `repere.gd`, à justifier) et appelée par les deux écrans : ils tournent ensemble.
- ECDIS : en N UP, `_rotation` = cette valeur ; **C UP et H UP inchangés**.
- Carte de l'instructeur : rotation **seulement quand le fond S-57 est actif** ; fond hérité inchangé.
- **Signe prouvé par des chiffres**, pas à l'œil seul : (1) un méridien du graticule vertical à l'écran à 0,1° près à Dunkerque, au Havre et à Cherbourg ; (2) un relèvement vrai connu lu juste sur les deux écrans (alignement d'entrée du Havre d'après le S-57 ou deux points de positions WGS84 connues : le relèvement vrai calculé contre celui mesuré à l'écran entre leurs pixels).
- Clic, glissé et sélection posés au bon endroit après rotation (carte de l'instructeur et ECDIS) : écart chiffré en mètres.
- Textes gardés droits ; symboles orientés justes (cap, vecteur, coque) ; flèche du Nord juste.
- Essais de la recette G2 rejoués (portes au poste instructeur, carte sans « triangulation failed », zoom, navire hors champ).

## Deux étapes, fichiers disjoints
- **Étape 1 (agent `interface`)** : la fonction commune dans `socle\`, l'ECDIS (`poste\ecdis\ecran_ecdis.gd` et ce qui suit), ses preuves. Commit.
- **Étape 2 (agent `instructeur`)** : la carte de l'instructeur (`poste\carte_2d.gd` et ce qui suit), en appelant la fonction commune de l'étape 1 sans la modifier ; ses preuves, et la preuve « deux écrans ensemble » (même relèvement, même angle de méridien). Commit.
Commits sur `chantier/nord_vrai` : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, mêmes valeurs pour `GIT_COMMITTER_*`, message en français, aucune mention de l'outil, aucune ligne Co-Authored-By ; en-têtes ETDEL gardés. Journal `journal\nord_vrai.md` (chaque étape ajoute sa section). Compte rendu court : diff résumé, SHA, chiffres des preuves, captures.
