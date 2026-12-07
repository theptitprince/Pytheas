<!-- ETDEL © 2026 — journal de la tâche monde_chaine_257_255 (agent monde_socle, voie de la côte anglaise est, 28/11/2026) -->
# Chaîne des tuiles 9/257/171 et 9/255/171 : recette CONFORME, preuve 27/27, commit a175ce3 ; arrêtée à l'extinction du PC (23 h 20) pendant `monde --controle`
- **Départ** : `chantier/manche_angl_est` à c88a647, arbre propre ; `build` du monde 3b7a7c50344c. Les 33 MNT de base sont à l'empreinte de leur fiche (`base_hastings` ff3d9693, `base_opale` fce3c850, `base_douvres` 287f8523, `base_wight` 02246197). `base_brighton` manquait : recopié de `manche_angl_est_255`, ef55bb9c, à l'empreinte de sa fiche.
- **monde.toml** : `base_douvres = 91`, `base_brighton = 92`, les deux en fin de la liste `base` ; `tuiles_9` reçoit [255, 171] et [257, 171] ; `tuiles_11` reçoit les onze tuiles de la tâche ; chaque ajout est commenté et daté.
- **Dérivés et cellules** (deux exports aux mêmes octets chacun) : XX3DOVER éd. 1 **5cfaf8be** ; XX3OPALE éd. 2 **f7709ff9** (356e8a63 avant) ; XX3BRIGH éd. 1 **53919687**.
- **Coutures** (`base_couture`) :
  - douvres/opale passe ; mer égale au bit (15 765 mailles), terre aussi (6 mailles) ; Opale reste dans la remise ;
  - hastings/douvres passe : mer égale au bit, terre à 6,2 mm au plus ;
  - douvres/large_berck passe : mer égale au bit ;
  - brighton/hastings passe : 4 mailles de mer à 12 mm (Peacehaven, écart accepté), terre à 11,7 mm ;
  - brighton/large_sussex passe : mer égale au bit ;
  - wight/brighton ne se juge pas : les contours ne se touchent qu'en un point (544489,69 ; 609905,24). L'outil s'arrête, faute de bord commun. Le journal 255 a trouvé le MNT égal au bit sur le recouvrement du coin.
- **Balisage** : `base_balisage.py` n'est pas dans la tête ; il n'existe que dans `chantiers\balisage_base` (4f94b4b). `--compter` n'a pas été lancé, les mentions n'ont pas été ajoutées, et les maîtres n'ont pas de balisage.
- **Chaîne** :
  - `grilles --controle` : la 1re passe s'arrête sur « fonds_25 change », la 2e passe (394 tuiles, 23 de 9).
  - Les grilles changées sont nos treize tuiles, plus 11/1024/687, 11/1027/686 et 9/256/171 (altitude.bin des voisines de Hastings) et 9/258/171 avec 11/1034/685 (Calais, MNT fce3c850 d'Opale). Elles ont été passées à `monde --tuile`, qui a duré 35 min.
  - `donnees_moteur --monde --controle` passe. `paquet --monde --controle` passe : version **5ac97190dbc3**, 39 cellules, 1 566 fichiers, disque = manifeste.
  - **Recette CONFORME** : 525 contrôles, 0 écart. **Preuve FAITE** : 27/27, finie vers 22 h 10.
- **Arrêt** : `monde --controle` complet, lancé à 22 h 11, a été arrêté à 23 h 20 par l'orchestrateur (ETDEL, PC éteint), au début de la 2e passe. Rien ne tourne.
  - `build/monde` est peut-être réécrit en partie. Seule la version 5ac97190dbc3 (manifeste, avant ce lancement) a été contrôlée.
- **Demain, dans la copie** (PYTHONPATH=., PYTHONIOENCODING=utf-8) :
  1. `python -m outils.monde_3d.monde --controle` (environ 2 h 15) ;
  2. `python -m outils.monde_s57.paquet --monde --controle` (environ 30 min). La version doit rester 5ac97190dbc3 ; sinon, reprendre depuis `donnees_moteur` (environ 2 h 30 de plus) ;
  3. table des octets (2 min) : `python -m outils.monde_recette.octets --releve <apres.sha>`, puis `--avant <scratchpad>\angl_est\chaine\avant.sha --apres <apres.sha> --zones base_douvres,base_opale,base_brighton --toml-avant c88a647`.
  - Il reste environ 2 h 50 si la version ne bouge pas.
- **Reprise du 29/11, arrêt sur un changement de version** :
  - `monde --controle` complet : code 0, 98 min, deux passes ;
  - `paquet --monde --controle` : code 0, 24 min ; la version passe à **a15f105bb0f0** (847 851 852 → 847 851 872 octets). Arrêt, comme la consigne le demande.
  - Cause : un seul fichier hors de nos tuiles, `tuiles/15/16397/11163/terrain.glb` (Le Havre), b29155bc → f99e7c9b, altitude.bin inchangé. Il entre dans la classe `--regle-sol`. Le `monde --tuile` ne l'avait pas refait, le monde complet l'a refait.
  - La recette et la preuve ont été faites sur 5ac97190dbc3, pas sur a15f105bb0f0. La suite, à décider par « monde » : `donnees_moteur`, `paquet`, `recette`, `preuve`, `monde --controle`, `paquet` (environ 4 h 30).
  - Octets face à 3b7a7c50344c, avec `--regle-sol`, 9 écarts hors classe : `build/angl_est_chaine/` (5 fichiers posés le 28/11 à 23 h 20, pas par moi, hors du monde livré) et `build/enc/ENC_ROOT` (CATALOG.031, XX3BRIGH, XX3DOVER, XX3OPALE, attendus).
  - Le reste est dans ses classes :
    - tuiles neuves : 2 de 9, 11 de 11 ;
    - tuiles changées : 9/256/171, 9/258/171, 11/1024/687, 11/1027/686, 11/1034/685 ;
    - coutures des voisines ;
    - fichiers globaux ;
    - zones nommées : XX3OPALE changée, XX3DOVER et XX3BRIGH neuves, dérivés des trois fenêtres.
  - Aucun fichier versionné n'a changé, donc pas de commit.
- **Commit** : a175ce3 (`config/monde.toml` seul), sans MNT ni donnée.
- **Non fait, non vérifié** : `monde --controle` final ; `paquet` final ; la table des octets ; la couture wight/brighton, non jugeable par l'outil ; le balisage ; aucune vue neuve (les vues 01 à 03 des journaux 257 et 255 restent celles des dossiers) ; la cause du changement des altitude.bin de 11/1024/687 et 11/1027/686, non analysée ; aucun outil commun modifié.
## Références
Utilisés : tâche `monde_chaine_257_255`, `monde_voies_regles` ; journaux `monde_base_257_171`, `monde_base_255_171` ; outils `derives`, `exporteur`, `base_couture`, `grilles`, `monde`, `donnees_moteur`, `paquet`, `recette`, `preuve`, `octets`. Utiles : `docs/30_monde.md` § 7.8, 7.10.

## Tuiles voisines de Hastings (29/11/2026)
- **Mesure** (altitude.bin de `fusion_seine\build`, égal au relevé avant, contre `manche_angl_est\build`) : 9/256/171 139 mailles sur 64 009, max 5,7 mm ; 11/1024/687 37, max 2,2 mm ; 11/1027/686 23, max 1,4 mm. Toutes à moins de 200 m du bord de la fenêtre base_hastings : lon 0°00' (Lambert x 593,2 à 594,0 km, y 616 à 660 km, côté base_brighton) et lon 0,70° E (x 642,4 à 643,2 km, y 632 à 657 km, côté base_douvres). Aucun NaN.
- **Cause** : ni les rangs (la base n'a pas de rang ; ses fenêtres ne se recouvrent pas, polygones d'aire commune 0, `_bases` l'impose) ni un MNT différent (base_hastings ff3d9693 des deux côtés). Les rectangles des MNT se chevauchent sur 2 km (liseré) ; avant, la maille de 25 m hors de toutes les fenêtres prenait le MNT de base_hastings, maintenant celui de base_brighton ou base_douvres, qui la possèdent (fenêtres d'abord). Ces MNT diffèrent de l'ordre du mm (douvres, max 6,3 mm) à 0,31 m (brighton, en rectangle entier) ; les moyennes de 50 et 200 m (`base_agr`) à cheval sur le bord changent d'autant.
- **Jugement** : effet attendu de la règle fenêtre puis liseré, pas un défaut ; écarts dans le bruit des coutures (6,2 et 11,7 mm).
- **Correction proposée** : aucune ; si l'on voulait ces tuiles intactes, il faudrait retirer le liseré de base_hastings, ce que la règle ne prévoit pas.
- **Non vérifié** : le maximum exact de 0,31 m n'a pas été localisé (sans doute loin du bord) ; la source du « 9/258/171 et 11/1034/685 » (Calais) n'a pas été étudiée.
