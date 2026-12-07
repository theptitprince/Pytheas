Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `rendu3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\rendu3d.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\pyramide_phileas` (branche `chantier/pyramide`). Lis les comptes rendus `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_bati_niveaux.md` et `rendu3d_chargement_lent.md`.

## But
1. **Niveaux de détail du bâti.** Le monde décrit maintenant le bâti de chaque tuile en nœuds. Le contrat est dans l'en-tête de `D:\CLAUDE_CODE\_SIMU\chantiers\3D\outils\monde_3d\bati.py` (`DISTANCES`) et dans `monde.json`, clé `"bati": {"noeuds": {"corps": null, "detail": 600.0}}`. `detail` s'ajoute à `corps` et se cache au-delà de 600 m. Applique ces distances dans Phileas, au chargement du bâti (`decor_tuiles`), par `visibility_range_end` (et sa marge), lues dans `monde.json` et non codées en dur. Vérifie comment Godot mesure la distance : de la caméra au centre de l'AABB du nœud, ou autrement. Un nœud `detail` qui couvre toute une tuile serait alors mal jugé. Dis ce que tu fais pour que la distance soit celle de chaque bâtiment, au besoin un nœud par bâtiment ou par groupe. Un monde sans la clé `bati` se charge comme aujourd'hui.
2. **Chronomètre du chargement** : la ligne « décor : … chargés en x s » doit compter depuis le premier chargement, pas depuis l'ouverture de la session (constat de ton compte rendu).

**Contrôles** : sans fenêtre (`--headless`), sur le monde produit (`D:\CLAUDE_CODE\_SIMU\chantiers\3D\build\monde`, en lecture), avec une tuile du Havre qui a des nœuds `detail` si elle existe déjà ; sinon, une tuile de test faite dans ton scratchpad. Le nœud doit être visible à 500 m et caché à 700 m. Aucune erreur dans le journal. N'ouvre aucune fenêtre sur l'écran d'ETDEL.

**Fichiers** : `chantiers\pyramide_phileas` seulement, dans le module du décor. Commit sur `chantier/pyramide` autorisé si les contrôles passent : identité `theptitprince <36377563+theptitprince@users.noreply.github.com>` par variables d'environnement, message en français, sans mention d'outil ni de Co-Authored-By, en-tête « ETDEL © 2026 » sur chaque fichier touché. Lance tout en avant-plan, et ne rends la main qu'une fois conclu.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_bati_niveaux.md`, 10 lignes au plus. Réponse finale : quatre lignes, avec le SHA du commit.
