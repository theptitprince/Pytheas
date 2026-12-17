<!-- ETDEL © 2026 — tâche : carte de la zone d'essai au poste instructeur (essai du 17/12/2026) -->
# Carte de la zone d'essai au poste instructeur

Chantier `carte_essai`, branche `chantier/carte_essai`. Rapport : `.claude/taches/journal/essai_17_12_carte_essai.md`.

## Retour d'ETDEL (17/12/2026, dossier d'essai)
« La zone d'essai ne charge pas sa carte dans le panneau instructeur. » Vu à l'écran : carte vide, avec seulement le carroyage.

## Faits établis (lecture du code et du fichier, rien de rejoué)
- `Pytheas/monde/essai/paquet/carte/rendu_s57/XX5ESSAI.json` date du 11/11/2026 : ses coordonnées sont dans l'ancien plan local (points autour de n −150, e 9990). Depuis le 15/11/2026 la zone `essai` se calcule en Lambert Manche (`zone.py` l. 553-557, `geo.py`).
- Un rendu existant suffit à `a_une_carte()` (`Phileas/socle/carte_s57/carte_s57.gd` l. 403), ce qui coupe le fond 2D (`instructeur.gd` l. 896-904, `carte_2d.gd` l. 780-783) : écran vide.
- Seul le monde se re-rend au chargement (`zone.py` l. 772) ; `rendre_paquet` (`rendu_s57.py` l. 342) ne se lance qu'à la main, `construire.bat` ne le lance pas.

## À faire
1. Refaire le rendu par son outil, sans retouche à la main : `python -m pytheas.outils.rendu_s57 --zone essai`. Vérifier que les coordonnées tombent dans l'emprise de la zone et que l'empreinte du paquet suit.
2. Un essai automatique qui aurait attrapé le défaut : le rendu de chaque zone livrée recoupe l'emprise de sa zone. Dire pourquoi aucun essai existant ne l'a vu.
3. Chercher si le même rendu périmé touche l'ECDIS de cabine sur `essai` (`rendu_s57.py` l. 1 le dit commun) et le radar ; le dire, corriger si c'est le même fichier.
4. Contrôle réel : serveur sur un scénario `essai_*`, poste instructeur, capture de la carte dans `captures\essai_17_12\` (hors dépôt).
5. Essais ciblés des tests qui lisent la zone `essai` ou son empreinte. Pas de suite complète : l'orchestrateur la joue une fois sur `main`.

## Hors périmètre
La garde côté Phileas (`a_une_carte()` seulement si une cellule recoupe l'emprise) : à proposer au rapport, pas à coder. Le monde `manche`. Le retrait de la zone d'essai (§ 7.16).

## Règles
- Commits sur la branche du chantier, identité `theptitprince` par variables d'environnement, sans mention de l'outil ; ni push ni fusion.
- Avant tout essai qui ouvre des ports réseau (pytest du serveur, lancement réel), demander le signal à l'orchestrateur : plusieurs chantiers tournent en même temps.
- L'ordinateur s'éteint à 23 h le 17/12 : tout commité avant 22 h 45, avec un « État pour une reprise » en tête du rapport.
- Rapport : ce qui est prouvé, ce qui est rapporté sans être rejoué, ce qui n'est pas vérifié.

## Références
Documents utilisés : `docs/00_cadre.md` § 4.7 ; `docs/30_monde.md` § 7.12 ; `docs/50_postes.md` § 11.2 ; `Pytheas/pytheas/outils/rendu_s57.py` ; `Pytheas/pytheas/commun/zone.py`, `geo.py` ; `Phileas/socle/carte_s57/carte_s57.gd` ; `Phileas/instructeur/instructeur.gd`.
Documents utiles : `docs/90_organisation.md` § 14 ; `Pytheas/CHANGELOG.md`, section « En cours ».
