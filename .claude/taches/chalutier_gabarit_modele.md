<!-- ETDEL © 2026 — tâche : chalutier, modèle reçu introuvable depuis un chantier et gabarit « peche » aveugle -->
# Chalutier : modèle reçu trouvé depuis un chantier, gabarit `peche` qui voit devant

Tu es l'agent `navires` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\navires.md` ; lis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, `docs/40_navires.md` l. 124 et 198, et le relevé `.claude\taches\journal\navires_chalutier_franc_bord.md`). Tu tournes sans personne pour te répondre : décide et note tes choix au compte rendu.

**Copie de travail, la seule où tu écris** : `D:\CLAUDE_CODE\_SIMU\chantiers\chalutier_phileas` (Phileas, branche `chantier/chalutier`, depuis `main` 24b2da3). Copie neuve : `godot --headless --path . --import` une fois d'abord. N'écris rien dans `Phileas`, `chantiers\pyramide_phileas`, `chantiers\pyramide`, `Pytheas`, `_SIMU_ESSAI`. Une cabine d'ETDEL tourne (port 47300) : n'y touche pas, n'ouvre aucune fenêtre. Aucun commit, pas de `git stash`, aucun téléchargement.

## 1. Modèle reçu introuvable depuis un chantier (`navires3d/modele_tiers.gd`, `dossiers()` l. 77)
Hors exe, la seule racine est `res://../Pytheas` ; depuis `chantiers\<nom>_phileas` elle donne `chantiers\Pytheas`, qui n'existe pas, et la cabine retombe sur le gabarit. Ajoute, dans l'ordre et sans rien retirer : si le dossier du projet se nomme `<nom>_phileas`, la racine `res://../<nom>` (copie Pytheas voisine) ; puis `res://../../Pytheas` (dépôt Pytheas de `_SIMU`). Commentaire d'une ligne. Regarde si `vitrine.gd` l. 154 et 514 ont le même défaut ; s'ils l'ont, même correction par la même fonction, sans en écrire une seconde.
Contrôle headless : un petit script `tests/essai_modele_tiers.gd` (ignoré par git) qui affiche `dossiers()` et `trouver("peche_chalutier_20m")` depuis la copie ; le modèle doit être trouvé (dans `chantiers\chalutier\` n'existe pas : c'est `_SIMU\Pytheas\navires\peche_chalutier_20m` qui doit sortir).

## 2. Gabarit `peche` aveugle (`navires3d/gabarits.gd`, `peche()` l. 964 et l. 128-153 ; `coque.gd`)
Relevé : shelter d'au moins 1,0 m (minimum du code) au-dessus du franc-bord, pavois de 1,1 m fixe : pont du shelter à 2,50 m, pavois à 3,6–4,2 m ; plancher de la timonerie à `hauteur_oeil` − 1,70 = 1,80 m, sous le pont du shelter ; œil à 3,50 m, sous le pavois ; plage arrière sous le pavois quand `chateau_arriere` est en arrière d'elle. But : quelle que soit la fiche, **la timonerie et les plages posent leur plancher sur le pont qui est sous elles, et l'œil (plancher + 1,70) dépasse le haut du pavois devant lui d'au moins 0,5 m** (`# ESTIME`, méthode : hauteur d'appui d'un pavois de chalutier, à écrire). Plus petit changement : contrainte dans le calcul des hauteurs, pas de nouveau réglage de fiche. Ne change pas `hauteur_oeil` de la fiche ni la physique : si l'œil de la fiche est trop bas pour le gabarit, c'est le shelter et le pavois du gabarit qui s'abaissent (shelter minimum à revoir), et tu notes au compte rendu l'écart entre l'œil de la fiche et celui du gabarit.
Les deux navires concernés : `peche_chalutier` (16 m, sans modèle reçu : c'est lui qui montre le gabarit en vrai) et `peche_chalutier_20m` (gabarit vu seulement quand le modèle n'est pas trouvé). Fiches : `D:\CLAUDE_CODE\_SIMU\Pytheas\navires\<id>\navire.toml` (lecture seule).
Contrôle headless : script `tests/essai_gabarit_peche.gd` (ignoré par git) qui construit le gabarit des deux fiches et affiche, au-dessus de la flottaison, pont du shelter, haut du pavois avant/milieu/arrière, plancher et œil de la timonerie et des plages ; avant et après. Vues `vitrine.tscn -- --vues` seulement si elles tournent sans fenêtre (sinon le dire).

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\chalutier_gabarit_modele.md`, 20 lignes au plus : fichiers et lignes changés, cotes avant/après des deux navires, sorties des contrôles, ce qui n'a pas été vérifié, références en fin. Réponse finale : cinq lignes au plus.

## Références
Utilisés : `.claude\taches\journal\navires_chalutier_franc_bord.md` ; `docs/40_navires.md`. Utiles : `docs/50_postes.md` (vue de la passerelle) ; `docs/recherches/j10_pnj.md` (chalutier de 16 m).
