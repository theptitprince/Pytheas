ETDEL © 2026 — tâche : radar, grille et repères gardés d'un exercice à l'autre sur le même monde (25/11/2026)

Tu tournes sans personne pour te répondre : en cas de doute, applique le défaut écrit ici et note-le au rapport.

**Règle (ponytail ultra, ETDEL)** : le plus petit changement complet ; réemploi de l'existant ; rien d'ajouté qui ne soit demandé ; le compte rendu finit par ce qui n'a pas été fait ou vérifié.

## Décision (orchestrateur général, 25/11/2026)
Voie recommandée de `journal\radar_grille_cache_etude.md`.
- `ServeurRadar.installer` compare la zone nouvelle à l'ancienne, encore en mémoire :
  - par `is` : terres, décor, ouvrages, bathymétrie ;
  - par valeur : emprise, `cote_terre`, présence d'une marée d'un monde, `zone.maree` sans elle, géométrie des fleuves et des plans d'eau (`np.array_equal`).
- Le verdict part en clé `meme_monde` dans le message « exercice » de la file de contrôle **interne**.
- Le processus ne reprend grille et repères que pour l'exercice qui suit immédiatement (`ancien.numero == numero - 1`).
- **Au moindre doute sur la clé, on reconstruit** : cette règle se garde telle quelle (exception, champ absent, type inattendu, donc `meme_monde` faux).
- Les fenêtres fines ne sont **pas** gardées.
- Le protocole réseau ne change pas.

## Copie et périmètre
- `D:\CLAUDE_CODE\_SIMU\chantiers\radar_latence`, branche `chantier/radar_latence`, à 11c9d65 (`main`).
- Un seul fichier de code : `pytheas/serveur/capteurs/radar/processus.py`, plus un essai dans `tests/capteurs/` (hors git, suite rapide).
- Python : `D:\CLAUDE_CODE\_SIMU\Pytheas\.venv\Scripts\python.exe`, `PYTHONPATH` sur la copie, `pytheas.__file__` vérifié.
- Ports 47340 à 47343. PC partagé : n'arrête que tes processus.
- Harnais réemployable : `C:\Users\Etienne\AppData\Local\Temp\claude\a648d8d80300aa6b\b89423e3-a8c3-4b67-9479-0f5c9f694acb\scratchpad\radar_latence\harnais_depart\` (copie-le si tu le modifies).
- Aucun commit : l'orchestrateur commite.

## Essai (suite rapide)
- Même monde (zone identique, coefficient réglé entre deux exercices) : grille et repères repris.
- `maree_m` imposée, fichier de zone changé (objet `Zone` différent), géométrie de la marée différente, exercice non consécutif : reconstruction.
- Doute (champ manquant, exception dans la comparaison) : reconstruction.

## Preuves
1. Grille et repères gardés égaux aux reconstruits (`np.array_equal` champ à champ), sur `le_havre` et `manche`, avec et sans coefficient réglé entre deux exercices ; vérifie que le cache a servi.
2. Vidéo identique octet à octet, gardée contre reconstruite (`preparer_exercice` puis `calculer_lot` sur les mêmes instantanés), mêmes deux zones.
3. **Temps de reprise complet** au second « exercice » sur le même monde, avant/après, dans la vraie boucle (message de l'instructeur ou nouvel `installer`) : `monde_radar` côté serveur, dépicklage du message, grille, premier lot. Charge du PC notée.
4. **Fait à dire** : ce que l'écran montre pendant la reconstruction des fenêtres fines après un second « exercice » (grille grossière en service, image vivante ou figée). Lu dans le code, et vu dans les rayons envoyés si le harnais le permet.
5. Suite rapide `pytest -m "not lent" -q -p no:cacheprovider` dans la copie, chiffrée.

## Rapport
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\radar_grille_cache.md`, 30 lignes au plus : diff (lignes), essai, preuves chiffrées, le fait, non vérifié ; références en fin. Réponds en 10 lignes.
