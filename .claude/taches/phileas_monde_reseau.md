ETDEL © 2026 — tâche : essai par le réseau du monde manche, toute la cabine et le poste instructeur (23/11/2026)

## But
Vérifier, en lancement réel, que la cabine (vue 3D, sondeur, radar, ECDIS) et le poste instructeur lisent le monde `manche` en tuiles servi par Pytheas, tel qu'il sera livré au dossier d'essai. Aucun code n'est prévu : on corrige seulement un défaut qui empêche la lecture, et on le dit.

## Copies
- Phileas : `D:\CLAUDE_CODE\_SIMU\chantiers\pyramide_phileas`, branche `chantier/pyramide` (2af1afd). Seule copie où tu peux écrire.
- Serveur : code de `D:\CLAUDE_CODE\_SIMU\chantiers\pyramide` (branche `chantier/pyramide`, 28cf681), **en lecture seule** : un banc d'essais y tourne (n'y change rien, ne l'arrête pas). Python : `.venv` de la copie avec `PYTHONPATH` sur la copie (le `.venv` est installé en éditable vers `Pytheas\`) ; vérifie par `pytheas.__file__`. Monde : `chantiers\pyramide\monde\manche\` (1c1ef0a3d43e).
- Ports : 47330/47331 seulement (47300, 47310 et 47320 peuvent être pris). N'arrête que tes processus. N'écris jamais dans `Pytheas\`, `Phileas\`, `_SIMU_ESSAI`.

## À essayer
Scénarios `manche_eflexer_maquette` et `le_havre_eflexer_maquette` (zone `manche`, marée du monde) ; consulte `CLAUDE.md` (commandes) pour les lancements.
1. **Vue 3D par le réseau** : le décor est servi par le manifeste de Pytheas, pas lu sur le disque ; tuiles chargées, temps, mémoire, aucune erreur ; navire en route (quelques nœuds) sur 2 à 3 km : à-coups aux changements d'anneau ?
2. **ECDIS** (rôle carte S-57) : réception des 14 rendus, mémoire, choix entre bandes par échelle au Havre ; navire visible à sa position.
3. **Radar** (Phileas-Radar ou rôle radar) : vidéo reçue ; au Havre à 0,75 et 1,5 M, quais et digues dessinés (fenêtre fine de 5 m, en service ~8 s après le premier lot) ; à 6 M, côte au loin.
4. **Sondeur** : profondeur au Havre cohérente avec la carte et la marée du monde (~7,9 m au-dessus du ZH au départ).
5. **Poste instructeur** : carte du monde `manche` affichée, navire placé, marée du monde lue.
6. Captures de chaque point dans `D:\CLAUDE_CODE\_SIMU\captures\monde_reseau\`, planche en tête.

## Commit
Seulement si une correction est nécessaire dans Phileas : sur `chantier/pyramide` de la copie, identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`), message en français, aucune mention de l'outil de développement, aucune ligne Co-Authored-By. Un défaut côté serveur : rapporte-le, n'y touche pas.

## Rapport
`.claude\taches\journal\phileas_monde_reseau.md`, 40 lignes au plus : résultat par point (conforme / défaut), mesures, captures, non vérifié ; références à la fin.
