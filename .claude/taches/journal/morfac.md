<!-- ETDEL © 2026 — compte rendu de la tâche morfac (agent monde_3d) -->
# morfac : rayon des MORFAC par CATMOR, coffre CATMOR 7 flottant

- Changement : `generer.py` (`RAYONS_CATMOR`, `coffre`, `rayons`, `tetes_ducs` sans coffre, `ouvrages` : coffre en pièce « flottant », liste des ducs estimés sans coffre), `monde.py` (`S["rayons"]`), `sol.py` (`classer` : empreinte « pieu » au rayon, coffre exclu). Commits e607a1b, bc42514 sur `chantier/morfac`.
- Rayons (CATMOR S-57) : 1 et 2 duc-d'Albe 1,5 m (inchangé, ESTIME) ; 3, 5 et autres 0,3 m = `banque_balisage.D_PIEU`/2 (ESTIME) ; 7 coffre 1,3 m = flotteur de 2,6 m `D_CHENAL` [ATLANTIC]. Aucune source trouvée pour un duc-d'Albe (recherche web : diamètres de bouées seulement).
- Coffre : cylindre (pas d'anneau) dans `flottants.glb` de sa tuile, coté depuis la flottaison (franc-bord 0,78 m, tirant 0,5 m) : même chemin que les pontons, donc aucun changement Phileas ni serveur ; ni `balisage.json` ni `obstacles.json` ne le portent.
- Preuve (générateur `--zone`, une zone à la fois, deux passes chacune) : passes 1 et 2 de port_2000 et de le_havre aux mêmes octets (`diff -r`) ; contrôle intégré de chaque passe : 28 « ok », aucun échec. Comparées au code d'avant (HEAD~2, même zone), nœud par nœud des .glb :
  - port_2000 : 8 `ouvrages.glb` changent (tuiles 604_470, 605_469, 605_470, 606_469, 606_470, 607_469, 607_470, 608_470) et 604_470 gagne un `flottants.glb`. Nœuds changés : 21 pieux CATMOR 5, 1 bollard CATMOR 3, 1 coffre CATMOR 7 (PDM-MORFAC-0012, passé de ouvrages.glb à flottants.glb) ; rien d'autre. Terrain, altitudes, autres tuiles : mêmes octets.
  - le_havre : `ouvrages.glb` de la tuile 604_471 seul ; nœuds changés : 9 pieux CATMOR 5. Ducs-d'Albe (CATMOR 1) inchangés.
  - Sont en plus différents : `manifeste.json`, `monde.json`, `tuiles/index.json` (empreintes).
- Écart à noter (hors de mon changement) : `fusion_seine\build\godot` (le_havre) n'est pas un témoin d'octets : il diffère déjà du code d'avant sur `altitude.bin` et `terrain.glb` de 603_471 et 604_471 ; la comparaison s'est donc faite à code d'avant.
- Non vérifié : zones antifer, seine_estuaire et la base ; `monde.py` (pyramide) non lancé ; seule la ligne 346 de `docs/30_monde.md` a été éditée par moi (gardée). Texte proposé pour la ligne 1107 : « Rayon des MORFAC par CATMOR et coffre CATMOR 7 flottant : faits (chantier/morfac, bc42514), prouvés sur port_2000 et le_havre ; restent les autres zones et la pyramide. »

Références : `docs/30_monde.md` § 7.8.4 ; `.claude/taches/monde_cadre_30_11.md` ; `outils/monde_3d/banque_balisage.py` (D_PIEU, D_CHENAL, [ATLANTIC]).
