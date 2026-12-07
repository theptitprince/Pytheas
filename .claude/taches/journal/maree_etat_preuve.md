<!-- ETDEL © 2026 — journal de la preuve en fenêtres de maree_etat (marée et brume locale dans tout_en_un), 28/11/2026 -->
# Preuve en fenêtres : marée et brume locale dans `tout_en_un` (maree_etat)

Copies : Pytheas `chantiers\maree_etat` (fb2ab0e, `pytheas.__file__` vérifié dans la copie, venv de la copie lancé avec `-m` et `PYTHONPATH=.`), Phileas `chantiers\maree_etat_phileas` (754a405). Rien modifié, rien commité. Serveur `python -m pytheas.serveur` sur la zone `manche`, ports 47970/47971, un serveur neuf par fenêtre, une fenêtre à la fois (Godot réel hors écran, `--position -6000,-6000`, pilote `--script` du scratchpad `maree_preuve\pilote.gd`, vrai événement F3 pour la bascule carte → passerelle).

## Pose
Navire joué (`ferry_eflexer`, `joue = true`, vitesse 0) posé à quai par le calcul de `accoster` (`exercice.py`, même fonction que le test `test_a_quai_le_havre`) sur la face `quai 20000041` (quai 41 du Havre) : 49,48221988° N, 0,10691390° E, cap vrai 84,119°, écart à la face nul. (Le statut « a_quai » ne vaut que pour les navires non joués, `exercice.py:777` : pose calculée, non déplacée par l'instructeur.) Scénarios `sc_pm`, `sc_bm`, `sc_brume` (scratchpad) : coefficient 95, Le Havre, `maree_pm_h` = 0 (PM) et −7,25 (BM au poste du quai, creux du modèle). Cadrage commun : `--vue tribord --site -35 --regard 20` (aileron tribord, quai à tribord, eau entre coque et quai à gauche).

## Marée lue par la vue (m au-dessus du ZH) / marée du modèle serveur au même point
Référence serveur : `maree_monde` de la copie, niveau au navire + 4,79 m (ZH sous le NM) à 5, 30, 120 s ; la vue `vue3d` (flux `monde`, champ publié par le serveur) donne la même valeur. Le « cible / affichée » est `_maree_cible` / `_maree_affichee`.

| Rôle | Instant | 5 s | 30 s | 120 s | Serveur (5/30/120) | Capture |
|---|---|---|---|---|---|---|
| `tout_en_un --passerelle` | PM | 7,94 / 7,94 | 7,94 / 7,94 | 7,94 / 7,94 | 7,938 / 7,938 / 7,938 | `me_pm_tout_passerelle.png` |
| `tout_en_un` carte, puis F3 | PM | 7,94 / 7,94 | 7,94 / 7,94 | 7,94 / 7,94 | idem | `me_pm_tout_carte.png` |
| `vue3d --passerelle` | PM | 7,94 / 7,94 | 7,94 / 7,94 | 7,94 / 7,94 | idem | `me_pm_vue3d.png` |
| `tout_en_un --passerelle` | BM | 0,96 / 0,96 | 0,96 / 0,96 | 0,96 / 0,96 | 0,958 / 0,958 / 0,959 | `me_bm_tout_passerelle.png` |
| `tout_en_un` carte, puis F3 | BM | 0,96 / 0,96 | 0,96 / 0,96 | 0,96 / 0,96 | idem | `me_bm_tout_carte.png` |
| `vue3d --passerelle` | BM | 0,96 / 0,96 | 0,96 / 0,96 | 0,96 / 0,96 | idem | `me_bm_vue3d.png` |
`zone.maree` = 0,0 dans tous les cas (marée fixe de la zone, `protocole.gd:3214`), non utilisée puisque la marée du navire est finie. Marnage 6,98 m au quai, sans rattrapage ni saut. Aucune SCRIPT ERROR.

## Brume locale de l'instructeur (zone de visibilité 0,27 mille = 500 m, polygone ±0,005° autour du navire, PM)
| Rôle | 5 s | 30 s | 120 s | Capture |
|---|---|---|---|---|
| `tout_en_un --passerelle` | 690 m | 689 m | 693 m | `me_brume_tout_passerelle.png` |
| `vue3d --passerelle` | 690 m | 689 m | 693 m | `me_brume_vue3d.png` |
Visibilité hors zone : 92 600 m (50 milles). Les deux fenêtres lisent la même valeur et dessinent la même brume (ciel, immeubles et eau délavés au loin, quais proches nets). 690 m et non 500 m : le navire est à 361 m du bord est-ouest de la zone, raccord linéaire sur la bordure intérieure (`champs.py:86-101`, `bordure_m` de 500 m par défaut), pas un défaut.

## Verdict
**Passé** : `tout_en_un` lit la marée et la visibilité au navire comme `vue3d`, à la carte puis basculé comme directement en passerelle, à PM comme à BM ; accord au centième avec le modèle du serveur. Sur les captures de BM l'eau est bien plus bas qu'à PM par rapport au quai (même cadrage).

## Défauts
Aucun dans le périmètre. Remarques : le navire joué à vitesse nulle dérive (0,2 à 0,3 nœud sur 2 min, route fond 346° à PM, 5° à BM), sans effet sur la preuve ; les captures `tout_en_un` et `vue3d` n'ont pas le même cadre (panneau conning à droite de `tout_en_un`), donc pas superposables.

## À voir par ETDEL
Hauteur de l'eau contre le bord du quai à l'écran réel (le Havre, quai 41), rendu de la brume et du niveau d'eau à la marée basse.

## Non vérifié
Marée du modèle comparée par calcul hors serveur (même code, `maree_monde`), non par une trame lue au même pas ; BM prise au creux du modèle au poste du quai (non à la BM du Havre à la table) ; poste instructeur non lancé.

## PID
Serveurs lancés puis arrêtés (`taskkill //PID`) : 10144 (premier essai, doublé par erreur puis arrêté), 22556, 25504, 22780, 26080, 22824, 23588, 23944, 5008 ; ports 47970/47971 libres ; les neuf Godot sont sortis seuls (SORTIE=0). Aucun autre programme touché.

## Références
Utilisés : `recette_maree_vue.md`, `maree_etat.md`, `recette_commun.md`, `tests\scenarios\test_trafic_a_quai.py`, `pytheas\serveur\scenario\exercice.py`, `pytheas\serveur\environnement\maree_monde.py`, `champs.py`, `poste\passerelle_3d.gd`, `poste\poste.gd`, `entrees\touches.gd`. Utiles : `docs/50_postes.md`, `docs/30_monde.md`.
