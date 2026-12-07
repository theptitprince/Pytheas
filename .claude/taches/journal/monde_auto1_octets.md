<!-- ETDEL © 2026 — journal monde_auto1_octets (automatisation, étape 1) -->
# Table des octets d'une fusion : `outils/monde_recette/octets.py`
- Usage : `python -m outils.monde_recette.octets --releve f.sha` (build/ hors recette/, format sha256sum) ; `--avant a.sha --apres b.sha [--zones z1,z2] [--toml-avant <commit>]` : table par motif, code 1 et liste des fichiers hors classe. Test : `python -m outils.monde_recette.test_octets`.
- Classes : tuile neuve/changée/disparue (altitude.* nouvelle doit figurer dans les listes de `config/monde.toml`, disparue en être absente ; avec `--toml-avant`, une neuve ne doit pas être déjà dans l'ancienne fiche) ; couture = terrain.glb des voisines ±1 de même niveau ; fichiers de la mère de 13 d'une 15 touchée ; globaux ; bati_<n>_<x>_<y>.glb d'une tuile admise ; `--zones` : derives/<zone>/ et ENC_ROOT.
- Preuve 1, recette → e2965bf : ADMIS, 162 écarts (38 tuiles de 15 neuves, 18 coutures, 5 ouvrages de 13 disparus, 6 bati, 4 globaux), sans option de zone.
- Preuve 2, e2965bf → hastings : avec `--zones base_hastings` ADMIS, 34 écarts ; sans l'option, code 1 sur `derives_u3.gpkg` et `XX3HASTI.000`.
- Preuve 3, fonds_25.bin de 9/253/173 falsifié : code 1, seul fichier cité.
- Écarts : voisines calculées en ±1, `monde.dependantes` non importé (il lirait les grilles) ; `--toml-avant` codé mais non nécessaire aux deux preuves (la fiche courante suffit) ; avec `--zones`, seules les cellules des zones nommées (nom_cellule de l exporteur, bandes 1 à 6) sont admises ; deux preuves rejouées, mêmes résultats.
- Commit : 9e5e906 sur `chantier/fusion_seine`.
## Références
Utilisés : tâche `monde_auto1_octets`, journal `monde_automatisation_etude` § 2 et § 5 ; `outils/monde_3d/monde.py` (en-tête, `dependantes`) ; `config/monde.toml`. Utiles : `docs/30_monde.md` § 7.8.
- Règle du sol (général, 26/11/2026) : `--regle-sol` admet tout terrain.glb changé ou disparu dont altitude.bin est présent et inchangé ; hastings→q59 : ADMIS (172 écarts, dont 168 terrain.glb), ARRET sans l'option (168) ; test : altitude.bin changé avec son terrain.glb, arrêt ; les deux preuves d'hier inchangées (162, 34).
