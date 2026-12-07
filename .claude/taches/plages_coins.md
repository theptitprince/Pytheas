<!-- ETDEL © 2026 — tâche : points de vue des plages de manœuvre aux coins, le plus en avant et le plus en arrière -->
# Plages de manœuvre : points de vue aux coins extrêmes

Tu es l'agent `navires` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\navires.md` ; lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, `docs/40_navires.md` § 8.6 l. 153-158, `docs/recherches/0151_plages_adresse.md`). Personne pour te répondre : décide et note chaque choix au compte rendu.

**Demande d'ETDEL (19/11/2026)** : « plage de manœuvre arrière et avant, il serait bon d'être au maximum permis par le bateau : dans les coins et le plus avancé ou reculé (sinon pour les distances c'est compliqué) ». Aujourd'hui les points au bordé (`x_borde_plage_*`, `y_borde_plage_*` de `[postes_de_vue]`) sont à environ 0,445 L_OA devant et 0,46 L_OA derrière le milieu (E-Flexer : 12 m de l'étrave, 10 m du tableau) : l'officier ne voit ni l'étrave ni le tableau et juge mal la distance au quai ou au navire devant et derrière.

## Règle (ESTIME, choix d'ETDEL, à écrire en commentaire de chaque fiche et dans `docs/40_navires.md` § 8.6 à la place de la règle des plages)
- **Arrière** : coin du tableau et du bordé, sur le pont de la plage arrière : homme contre le pavois ou la lisse, 0,3 m en dedans du tableau et 0,3 m en dedans du bord du pont (y = demi-largeur du pont à cet x − 0,3).
- **Avant** : point le plus en avant du pavois de son bord sur le pont de la plage avant où un homme tient encore debout contre lui : demi-largeur du pont ≥ 1,0 m (ESTIME : homme 0,3 m en dedans du pavois, place pour se tenir ; écris la méthode), y = demi-largeur − 0,3.
- Hauteur des yeux : pont **à cet endroit** + 1,70 m (la tonture monte vers l'avant : `hauteur_plage_*` suit ; les points au bordé n'ont pas de hauteur propre, vérifie dans `Phileas\socle\postes_vue.gd` `position_poste` qu'ils prennent `hauteur_plage_*`, et `x_plage_*` reste cohérent avec la plage).
- Un apparaux (chaumard, bitte, guindeau) sur le point : le plus près possible en dedans, dis-le.

## À faire
1. Toutes les fiches qui ont des plages (`Pytheas\navires\*\navire.toml`, 17 navires ; liste : `grep x_borde_plage`). Navires à modèle reçu : mesure sur `modele_importe.glb` posé (lancers verticaux, comme tes relevés précédents, ou `pytheas\outils\modele3d_gltf.py`). Navires sans modèle reçu (`ferry_eflexer`, `kvlcc2`, `ferry_hiroshima`, `peche_chalutier`, et les `*_maquette`/`_l7` s'ils ont des plages) : mesure sur le gabarit de Phileas (`navires3d/gabarits.gd`, `coque.gd`), headless. Valeurs à la main, au centimètre, chacune avec sa source (`# ESTIME : coin mesuré sur le modèle …`).
2. Copie de travail Pytheas, **la seule où tu écris** : `D:\CLAUDE_CODE\_SIMU\chantiers\plages` (branche `chantier/plages`, depuis `main`). `navire.toml` est suivi par git : vérifie que ce n'est pas un lien dur avant d'écrire (`fsutil hardlink list`). Ne touche jamais `modele_importe.glb` ni `manifeste.json` (liens durs partagés avec `main`) : pas de ré-import. Si la règle demande un changement de Phileas (gabarit sans pont à l'endroit du coin, test qui exige autre chose), **ne code pas** : décris-le au compte rendu, l'orchestrateur ouvrira une copie Phileas.
3. Contrôles : `godot --headless --path D:\CLAUDE_CODE\_SIMU\Phileas --script res://tests/coherence_navires3d.gd` avec `PYTHEAS_MODELES_TIERS=D:\CLAUDE_CODE\_SIMU\chantiers\plages` (yeux à 1,70 m du sol, points au bordé à 0,3 m du livet), lecture de chaque fiche par `pytheas.commun.bibliotheque` (`D:\CLAUDE_CODE\_SIMU\Pytheas\.venv\Scripts\python.exe`, `PYTHONPATH` = la copie, `pytheas.__file__` contrôlé), et une vue `vitrine.tscn -- --vues` ou une capture headless d'un poste de plage avant et arrière pour deux navires (E-Flexer et un modèle reçu) si elle tourne sans fenêtre (captures dans `D:\CLAUDE_CODE\_SIMU\captures\plages_coins\`). Port 47300 occupé par la cabine d'ETDEL : n'y touche pas. Aucun commit, pas de `git stash`, aucun téléchargement.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\plages_coins.md`, 25 lignes au plus : tableau par navire (x, y, hauteur avant/après, avant et arrière), méthode de mesure, choix faits, ce que Phileas devrait changer s'il le faut, contrôles, non vérifié, références en fin. Réponse finale : cinq lignes au plus.

## Références
Utilisés : `docs/40_navires.md` § 8.6 ; `docs/recherches/0151_plages_adresse.md`. Utiles : `Phileas\socle\postes_vue.gd`, `Phileas\tests\coherence_navires3d.gd`.
