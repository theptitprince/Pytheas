# Carte S-57 affichée sur un monde de Monde

Tâche à part, côté Pytheas et Phileas, à ouvrir dans `D:\CLAUDE_CODE\_SIMU\chantiers\geo_monde` sur ordre d'ETDEL (remarque du 15/11/2026 à l'essai de la maquette de Port 2000 : « je n'ai jamais la carte affichée »).

## Constat
Quand le serveur sert un monde produit par Monde (contrat du § 7.12.1 de `docs/30_monde.md` : `monde.json`, tuiles, `bathy/`, `balisage.json`), le poste n'affiche que la grille des sondes, jamais la carte marine. Cause lue dans `pytheas/commun/zone.py` : `_charger_monde` rend une zone avec `terres=()` et un paquet qui ne porte que les fichiers du monde, alors qu'une zone ancienne (`monde\essai\paquet\carte\`) porte le rendu S-57 produit par `pytheas/outils/rendu_s57.py`. Les cellules S-57 de Monde existent (`chantiers\3D\build\enc\ENC_ROOT` : `XX5P2000.000`, `XX5LEHAV.000`, cellules d'approche) mais ne font pas partie du monde livré.

## À faire
Étudier, puis présenter à ETDEL avant de coder : d'où le monde tire sa carte (cellules livrées avec le monde, ce qui touche le contrat du § 7.12.1, ou rendu fait à la copie) ; ce que `_charger_monde` doit publier pour que `rendu_s57.py` et la carte de Phileas (`instructeur/carte_marine/`, chantier `monde_phileas`) servent tels quels ; ce qui change côté Phileas, s'il y a lieu.

## Terminé quand
Serveur lancé sur `pytheas\banc_essais\scenarios\port_2000_eflexer_maquette.toml` : la carte de Port 2000 s'affiche dans le poste, le navire dessus à sa position ; de même pour `le_havre_eflexer_maquette.toml` ; les zones anciennes (`essai`) affichent toujours leur carte ; essai sans fenêtre joint.

## Règles
Ne rien modifier dans `chantiers\3D` ni `chantiers\base` ; un changement du contrat du monde se propose à ETDEL ; aucun commit sans son ordre, jamais de push ; aucune mention de l'outil de développement ; prévenir ETDEL avant d'ouvrir une fenêtre.

## Références
Documents utilisés : `docs/30_monde.md` § 7.12.1, § 7.16 ; `pytheas/commun/zone.py` ; `pytheas/outils/rendu_s57.py`.
Documents utiles : `docs/50_postes.md` ; `.claude/taches/journal/monde_port_2000_maquette.md`.
