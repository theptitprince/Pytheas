<!-- ETDEL © 2026 — tâche morfac (agent monde_3d) -->
# Coffres et ducs-d'Albe : rayon par CATMOR, et coffre CATMOR 7 flottant

Lis d'abord le cadre : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_cadre_30_11.md`. Ta copie : `chantiers\morfac`, branche `chantier/morfac`.

## Constats
- Le monde construit les MORFAC, coffres compris, en pieu fixe, dans `outils/monde_3d/generer.py` (vers la l. 279 ; écart connu, `docs/30_monde.md` § 7.x, RPJ-MORFAC-0029).
- **(d) Rayon** : le rayon du modèle ne dépend pas de la catégorie (CATMOR : 1 duc-d'Albe, 2 bollard, 3 pieu, 4 pieu…, 7 coffre). Cherche une source pour le rayon typique d'un duc-d'Albe et d'un coffre d'amarrage (normes, catalogues, ou le maître lui-même : emprise des SLCONS/MORFAC_A). Sinon, ESTIME avec méthode.
- **(e) Coffre CATMOR 7** : un coffre flottant (cylindre ou tore avec son anneau). Il flotte à la cote du niveau de l'eau du moteur, au lieu d'un pieu posé sur le fond. Regarde d'abord comment les bouées de `balisage.json` flottent : `donnees_moteur`, côté Phileas avec la marée. Fais de même, plutôt qu'une cote fixe. La banque a déjà des bouées (`banque/balisage/`) : réemploie leurs outils de modèle.

## À faire
1. Le code dans `generer.py`, et dans la banque si un modèle de coffre est à faire. Le coffre est un flottant comme les bouées, pour que le serveur et Phileas le traitent pareil : dis lequel des deux fichiers du monde le porte (balisage.json, obstacles.json ou placements) et ce que Phileas lit.
2. Essai : un MORFAC CATMOR 7 sort en flottant, un CATMOR 1 en duc-d'Albe au rayon sourcé.
3. Essai court sur le_havre et port_2000 seuls (leurs MORFAC) : liste des objets changés. La preuve de toutes les zones attend mon signal.
4. Si le coffre demande un changement côté Phileas ou serveur (lecture d'un nouveau type de flottant), arrête-toi et décris-le : c'est hors de ton périmètre.
