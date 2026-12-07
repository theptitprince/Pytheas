<!-- ETDEL © 2026 — tâche : homme penché aux plages borné par le dégagement du modèle -->
# Homme penché aux plages : borné par le dégagement du modèle

Tu es l'agent `interface` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\interface.md` ; lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, `docs/40_navires.md` § 8.6 et sa question 8, `docs/50_postes.md` § 11.2). Personne pour te répondre : décide et note tes choix.

**Décision d'ETDEL (22/11/2026)** : « Borner le penché ». Les points de vue au bordé des plages sont maintenant aux coins extrêmes du navire (fiches de `D:\CLAUDE_CODE\_SIMU\Pytheas\navires\*\navire.toml`, `x_borde_plage_*`, `y_borde_plage_*`, `hauteur_plage_*`, dans `main` depuis le 22/11). L'homme penché (`socle/postes_vue.gd`, `penche()` l. 123 : yeux portés jusqu'à `retrait + PENCHE_DEHORS` en dehors et `PENCHE_BAISSE` plus bas selon le regard) fait passer la caméra à moins de 0,2 m du modèle, voire au travers, sur six points : `conteneurs_cma_cgm_marco_polo` arrière (bittes), `roulier_coraggio` et `transporteur_voitures_k` avant (pavois ou rebord de 1,5 à 2,5 m), `ferry_pride_of_kent` et `petrolier_panamax` arrière, `peche_chalutier_20m` avant (journal `.claude\taches\journal\plages_coins.md`).

## But
Le déplacement penché est réduit, sur la droite qui va des yeux droits aux yeux penchés, pour que la caméra reste à au moins 0,25 m (ESTIME : plan proche de la caméra 0,2 m plus une marge ; écris-le) de toute géométrie du navire affiché, modèle reçu ou généré. Debout, rien ne change. Plus petit changement : un calcul fait une fois par poste de plage au chargement du modèle (pas à chaque image), qui donne la fraction admise du penché, appliquée dans `penche()` ou à son appel. Pas de physique, pas de nouveau champ du protocole ni de la fiche. Regarde d'abord ce que Phileas a déjà (collisions ou faces du modèle, `navires3d/`, `poste/passerelle_3d.gd`) et réutilise-le.

## Copie de travail, la seule où tu écris
`D:\CLAUDE_CODE\_SIMU\chantiers\penche_phileas` (Phileas, branche `chantier/penche`, depuis `main`). Copie neuve : `godot --headless --path . --import` une fois d'abord. Rien dans `Phileas`, les autres chantiers, `Pytheas`, `_SIMU_ESSAI`. Aucune fenêtre ; aucun commit, pas de `git stash`, aucun téléchargement. Modèles reçus : `PYTHEAS_MODELES_TIERS=D:\CLAUDE_CODE\_SIMU\Pytheas`.

## Contrôles
Script headless (ignoré par git, `tests/essai_penche.gd`) : pour les six points cités et deux points témoins sans gêne (E-Flexer avant et arrière), dégagement minimal de la caméra penchée au plus fort (regard vers l'extérieur à −40°) avant et après, et fraction admise. Attendu : ≥ 0,25 m partout après, fraction 1 aux témoins. `tests/coherence_navires3d.gd` sans défaut.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\penche_degagement.md`, 15 lignes au plus : fichiers et lignes changés, méthode, tableau avant/après, non vérifié, références en fin. Réponse finale : quatre lignes au plus.

## Références
Utilisés : `docs/40_navires.md` § 8.6, question 8 ; journal `plages_coins.md`. Utiles : `docs/recherches/0151_plages_adresse.md`.
