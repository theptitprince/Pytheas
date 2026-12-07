<!-- ETDEL © 2026 — compte rendu de la tâche monde_seine_aval_banque (agent monde_3d, 27/11/2026) -->
# Seine aval, banque et monde 3D : arrêt demandé à 20 h 42 (maître à changer ce soir)
Copie `chantiers\seine_aval` (00ac1c3), rien commité. Scripts : scratchpad `seine_aval_banque\`.
**Banque (faite, gardée)** : `banque_remarquables --zone seine_aval`, code 0, 1 modèle `vigie_lillebonne` (58 triangles, corps 36,5 m, jupe 8 m, origine déplacée de 2,80 m, cap défait 0°, 2 images identiques à la bibliothèque, hauteur 36,56 m au maître, écart 0 %).
- Ajouté : `banque/remarquables/vigie_lillebonne.glb`, SHA-256 f21f46fd37822f79d49281d8e3b91d7b21589735b23c81d967d0ca0a83a3a4d9.
- Modifié : `banque/catalogue.json`, SHA-256 7402a2c9…ab42aa → 25e38f4fc1d11fed7c034c3cb8d57474498fbf3834cbb5d35d0085a8bfc04c1f (+62 lignes, 0 supprimée d'après git diff).
- Preuve : SHA-256 des 186 fichiers de `banque/` avant et après : seuls ces deux diffèrent (187 fichiers après).
- Planche : `build/apercus/seine_aval/amers_planche.png`.
**Monde** : `grilles` (sans argument) code 0, 1 min 22 : niveau 15 232 écrites (20 non, tuiles d'eau), 13 : 62, 11 : 83, 9 : 20, aucune maille sans source. `monde` sur 25 tuiles du contour (21 de niveau 15, 4 de 13, tirées de `tuiles_du_contour` et de la fiche), lancement direct : passe 1 et passe 2 code 0 (~18 min chacune), 1 610 fichiers, SHA-256 identiques (diff vide). `monde --controle` : lancé, **arrêté avant la fin** par mon arrêt de processus (PermissionError dans le log, sans valeur) ; code de sortie non obtenu.
**État de `build/monde`** : celui de la passe 2, complet et cohérent, mais le contrôle en cours a pu en réécrire une partie avant l'arrêt : à refaire de toute façon après le changement du maître.
**Vues** : non rendues. `build/apercus/seine_aval/terre_3d/` garde les trois PNG de l'étape 7 (19 h 43), pas ceux de cette tâche. Script prêt : scratchpad `seine_aval_banque\rendu\rendre_terre.py` (trois `terre_*` + deux vues de la vigie).
**Ménage** : `build/preuve_terre` et `build/copie_3d` supprimés (3 Go).
**Non vérifié** : contrôle du monde, vues, position, cap et hauteur de la vigie dans le monde.
**Références** — Utilisés : la tâche ; journal `monde_seine_aval_terre` ; en-tête de `banque_remarquables.py` ; `docs/30_monde.md` § 7.5, 7.8.4. Utiles : `config/monde.toml`.
