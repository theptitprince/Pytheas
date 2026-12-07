<!-- ETDEL © 2026 — journal octets_classes -->
# octets_classes
- Changement : `outils/monde_recette/octets.py` (`classer` : classes apercu, rapport, plans_eau, bati, derive egal, copie de travail ; `rapport_de`, `tuile_sur_zone`, `gpkg_egal` ; options `--build-avant`, `--build-apres`).
- Règles : apercus/<zone> des zones nommées ; rapports <zone>_*.md (plus longue zone connue de config/zones) ; plans_eau.json si git diff maree/plans_eau.json (--toml-avant, HEAD) ; bati_<z>_<x>_<y>.glb si la tuile recoupe l'[emprise] d'une zone nommée ; build/enc/ENC_ROOT/f admis si la cellule build/monde/ecdis est inchangée ou classée ; derives/<zone>/*.gpkg d'une zone non nommée, changé, admis si toutes les couches (gpkg_contents) sont égales ligne à ligne, lues dans les deux build/.
- Classe I : pas dans cet outil. C'est une tolérance de la recette (comblé de mer <= 0,10 m) sur des cotes ; aucun fichier de sortie mesurable, l'outil compare des octets.
- Essai : `test_octets.py::test_classes` (une ligne par classe + 4 écarts hors classe qui restent arrêt) : ok. Anciens essais : ok.
- Preuve : relevé C (apres_A -> C, zones Havre/Seine/Antifer) : 42 arrêts tombés, ADMIS 50 écarts. Relevé 9896 (q59 -> 9896) : 53 arrêts passés à 28, tous des derives/ de zones non nommées (antifer, havre_bassins, seine_estuaire, 23 base_*), à trancher par lecture. Relevé D : octets_D.sha n'existe pas (la chaîne D s'est arrêtée à la recette, avant le relevé) ; octets_apres_q59.sha est dans le scratchpad de fbde629b.
- Monde : rien ne change (outil de contrôle seul).
- Non vérifié : `--build-avant` n'a pas pu rejouer les 28 dérivés (build du relevé q59 disparu) ; gpkg_egal essayé seulement sur 3 paires du scratchpad (bord_terre/sortie, égales).
## Références
docs/30_monde.md § 7.8 ; .claude/taches/octets_classes.md ; monde_cadre_30_11.md
