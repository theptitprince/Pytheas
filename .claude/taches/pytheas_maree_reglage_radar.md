Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `capteurs` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\capteurs.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\maree_reglage`, branche `chantier/maree_reglage`, qui contient `main` (3b6f943) et le réglage de la marée par l'instructeur (7b827fc). Python : `.venv\Scripts\python.exe` de la copie.

## But
L'instructeur peut maintenant changer la marée du monde pendant l'exercice. Le serveur remplace alors son `MareeMonde` au début d'un pas et le journalise dans `monde.journal_maree`. Le radar, qui tourne dans un processus séparé avec sa propre copie du modèle, doit suivre ce changement à partir du même pas.

## Contexte
Lis d'abord, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` : `pytheas_maree_reglage.md` (section « Ce que le radar devra recevoir »), `pytheas_maree_radar_cache.md` et `radar_fenetre_fine.md`. Code : `pytheas/serveur/capteurs/radar/processus.py` (cache par case, fenêtre fine, `niveau_fenetre`), `pytheas/serveur/monde.py` (`regler_maree`, `journal_maree`) et `pytheas/serveur/environnement/maree_monde.py`.

## À faire
1. Côté serveur du radar (`ServeurRadar.rappel` ou l'endroit où le monde du radar lui est transmis) : détecter un nouvel élément de `monde.journal_maree` et le mettre dans la file de contrôle du processus radar, avec son numéro de pas, dans l'ordre des instantanés. Le modèle est picklable.
2. Côté processus radar : prendre le nouveau modèle pour les lots dont le pas est ≥ ce pas, jamais avant. Repasse par le même chemin que le modèle chargé au départ (masques retirés, comme `replace(modele, masques=())`).
3. Les repères (grossière et fenêtre fine, plans, Seine) ne dépendent que de la position : garde-les. Vérifie qu'aucune valeur mise en cache ne dépend du coefficient ni de l'heure. Le niveau d'écluse (PM − 0,50) doit être recalculé avec le nouveau modèle.
4. Au plus petit : aucun changement au protocole, ni au serveur hors de `capteurs/radar/` et de l'endroit qui transmet au radar. Si un autre fichier doit changer, dis-le avant.

## Contrôles
- Un réglage au pas N donne, aux lots de pas ≥ N, des balayages identiques au bit près à ceux d'un exercice lancé avec ces réglages. Avant N, les balayages sont inchangés.
- Une session avec réglage se rejoue au bit près, balayages radar compris.
- Avec et sans cache, les balayages restent identiques au bit près après un réglage.
- Durée des lots : inchangée hors du pas de réglage (Seine et chenal, comme `radar_fenetre_fine.md`). Dis le coût de la réception du modèle.
- Non-régression : rejeu au bit près des sessions sans réglage (`essai`, `manche`) et `essais_maree\essais.py` à 0 échec, s'il est présent.
- Ports TCP 47320 et UDP 47321. Sessions dans `essais_maree\` de la copie, jamais dans `Pytheas\enregistrements`. Monde : `monde\manche\` de la copie, sinon `D:\CLAUDE_CODE\_SIMU\Pytheas\monde\manche`.

## Limites
Fichiers accordés : `pytheas/serveur/capteurs/radar/`, et l'endroit du serveur qui transmet au radar (dis lequel). Ni `docs/`, ni Phileas, ni téléchargement, ni cabine. N'arrête que tes propres processus. **Ne commite pas** : l'orchestrateur relit puis commite.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\pytheas_maree_reglage_radar.md`, 15 lignes au plus, terminé par les références. Réponse finale : trois lignes.
