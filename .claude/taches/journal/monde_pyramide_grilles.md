<!-- ETDEL © 2026 — compte rendu de la tâche monde_pyramide_grilles (agent monde_3d) -->
# Grilles d'altitude par tuile z/x/y (tâche 4 du contrat) — 17/11/2026

Un fichier neuf, `chantiers\3D\outils\monde_3d\grilles.py` (dépôt Monde, `chantier/3D`, f7c1332) ; rien d'autre de modifié, aucun commit, aucun téléchargement. Sorties sous `build/monde/tuiles/` seulement.

## Le module
- `preparer(zone, monde)` : maîtres de la zone par rang, PM95 (égale entre maîtres, sinon arrêt), MNT et contours, `DRGARE_A` (lus par `generer.lire_maitre`, cote = ZH du maître − DRVAL1), MNT de la base (SHA-256 = `[mnt].empreinte`, sinon arrêt), F5 sur la boîte des MNT maîtres calée sur 200 m, agrégats 13/11/9.
- `_blocs(a, k)` : mailles fines de chaque maille grossière (k × k) ; `_agreger(S, pas)` : fond dragué à plat, sinon majorité terre/eau sur F5 complet (égalité → eau), moyenne du côté choisi ; NaN ailleurs.
- `_base(S, pas, i, j)` : base bilinéaire au centre (5 et 10 m), moyenne de 2 × 2 et 8 × 8 mailles de 25 m (50 et 200 m), NaN hors de son MNT.
- `rectangle(z, x, y)` : contour, rectangle des mailles qui touchent la tuile, mailles possédées (centre dans le contour) ; `grille(S, z, x, y)` : valeurs de la tuile (F5 ou agrégat, base là où il manque, NaN hors des mailles possédées).
- `produire(S, tuiles)` : écrit `altitude.bin` / `altitude.json` (en-tête de `generer.py`, `pas_m` en flottant comme aujourd'hui) ou efface ceux d'une tuile non écrite.
- `_attendue(S, z, i, j)` : seconde écriture de la règle 4 maille par maille depuis les MNT (pas depuis F5), sommes par `math.fsum`.
- `controler(S, zone, ecrites)` : contrôles ci-dessous ; `main()` : `--tuile`, `--controle` (deux passes, mêmes SHA-256, puis contrôles).

## Choix où le contrat ne tranche pas
- Tuile de 15 écrite seulement si au moins une de ses mailles vient d'un maître (F5) : § 7.5.2 règle 5 et S1 (b) ; sinon listée « non écrite », même si la base la couvre. C'est ce qui donne les tuiles de bassins sans maître attendues.
- Rectangle du fichier : de la maille sous le x et le y minimaux de la boîte du contour à celle sous les maximaux ; l'origine est donc le coin de cette boîte sur le réseau, pas sous le coin sud-ouest (15/16388/11183 : 599 740 / 472 740, le méridien penchant vers l'ouest ; le contrat donnait 599 750 en exemple).
- Fond dragué : le premier `DRGARE_A` qui contient le centre, maîtres par rang puis ordre du maître ; il l'emporte même si F5 est incomplet ; un `DRGARE_A` sans DRVAL1 est ignoré (aucun aujourd'hui).
- Couverture d'un MNT (maître ou base) : son rectangle entier (aucun NaN dans les quatre MNT). La base sert donc jusqu'à x = 634 000, pas seulement dans son contour (0°30′ E, x ≈ 632 100 à 633 450).
- Bilinéaire de la base : au bord de son MNT (moins d'une demi-maille), valeur de la maille du bord, sans extrapoler. Terre : cote strictement au-dessus de la PM95 (3,15 m) ; moyenne en double précision, puis float32.

## Essai (14 tuiles demandées, dont celles de la tâche) et contrôles, sortie réelle
`Monde\.venv\Scripts\python.exe -m outils.monde_3d.grilles --controle --tuile 15/16388/11183 --tuile 15/16396/11187 --tuile 15/16410/11188 --tuile 15/16427/11185 --tuile 15/16405/11194 --tuile 13/4096/2796 --tuile 13/4108/2797 --tuile 13/4107/2797 --tuile 13/4099/2797 --tuile 11/1025/698 --tuile 11/1024/698 --tuile 11/1027/699 --tuile 9/256/174 --tuile 9/255/174` (8,0 s en tout)
```
zone embouchure_seine : sources preparees en 3.3 s ; maitres ['le_havre', 'port_2000', 'seine_estuaire'], PM95 3.15 m, 29 fonds dragues
niveau 15 : 3 ecrites, 2 non ecrites ['16427/11185', '16410/11188'] ; mailles sans source 0 ; 0.0 s (0.00 s par tuile)
niveau 13 : 3 ecrites, 1 non ecrites ['4108/2797'] ; mailles sans source {'4107/2797': 27914} ; 0.1 s (0.02 s par tuile)
niveau 11 : 2 ecrites, 1 non ecrites ['1027/699'] ; mailles sans source 0 ; 0.0 s (0.01 s par tuile)
niveau 9 : 2 ecrites, 0 non ecrites [] ; mailles sans source {'255/174': 33265, '256/174': 25230} ; 0.0 s (0.01 s par tuile)
controle : deux passes de suite, memes SHA-256 sur 10 tuiles
controle : 10 en-tetes relus (colonnes x lignes x 4 = taille, origine multiple du pas), NaN hors des mailles possedees
controle : niveau 15, mailles des contours egales au MNT maitre au bit pres : le_havre 5419, port_2000 24576, seine_estuaire 292
controle : niveau 15, 164 tuiles, 4147453 mailles chacune a une seule tuile, aucune manquante dans l'union des contours
controle : niveau 13, 50 tuiles, 5058261 mailles chacune a une seule tuile, aucune manquante dans l'union des contours
controle : niveau 11, 11 tuiles, 711730 mailles chacune a une seule tuile, aucune manquante dans l'union des contours
controle : niveau 9, 3 tuiles, 194285 mailles chacune a une seule tuile, aucune manquante dans l'union des contours
controle : niveau 13, 2000 mailles tirees sur 303514 recalculees, egales au bit pres
controle : niveau 11, 2000 mailles tirees sur 129019 recalculees, egales au bit pres
controle : niveau 9, 2000 mailles tirees sur 128712 recalculees, egales au bit pres
controle : niveau 13, 13909 mailles dans un fond drague, a sa cote
```
- Écrites (10, au moins deux par niveau) : 15/16388/11183, 15/16396/11187, 15/16405/11194 (Honfleur), 13/4096/2796 (chenal dragué), 13/4099/2797, 13/4107/2797, 11/1024/698, 11/1025/698, 9/255/174, 9/256/174.
- Non écrites : 15/16410/11188 (Grand Canal, bassin sans maître ni MNT maître), 15/16427/11185 (Radicatel, sans maître), 13/4108/2797 et 11/1027/699 (entièrement à l'est de x = 634 000).
- Mailles sans source : 13/4107/2797, 27 914 (est de la base) ; 9/255/174, 33 265 (ouest de la base, x < 567 000) ; 9/256/174, 25 230. Durée : 3,3 s de préparation, puis 0,01 à 0,02 s par tuile. L'unicité des mailles est contrôlée sur toutes les tuiles de la fiche, le reste sur les tuiles écrites.

## Tout le monde (pour l'orchestrateur)
`cd D:\CLAUDE_CODE\_SIMU\chantiers\3D` puis `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe -m outils.monde_3d.grilles --controle` : 228 tuiles, estimé 10 s sans `--controle`, moins d'une minute avec (préparation 3,3 s, 0,02 s par tuile, deux passes, contrôles déjà faits ici sur toute la géométrie). Disque estimé : environ 35 Mo (mesure du contrat).

## Douteux ou non vérifié
- Le monde entier n'a pas été lancé : nombre réel de tuiles de 15 non écrites et de mailles sans source à voir sur sa sortie.
- MNT de l'estuaire d'une étape 4 non validée, pris tel quel. Moyennes : numpy (sommes par paires) contre `math.fsum` dans le contrôle ; égales sur les 6 000 tirages, une différence au dernier bit reste possible ailleurs (le contrôle la verrait).
- Un centre de maille posé exactement sur un côté de tuile n'irait à aucune tuile : aucun vu (contrôle « aucune manquante »).
- La base est employée sur tout son rectangle, au-delà de son contour (2 km au plus à l'est) : à confirmer, sinon la limiter au contour.

## Références
### Documents utilisés
- `.claude/taches/monde_pyramide_grilles.md` ; `.claude/agents/monde_3d.md` ; `CLAUDE.md` ; `docs/30_monde.md` § 7.3.4, 7.5, 7.6.4 ; journal `monde_pyramide_contrat.md` (points 1, 3, 6).
- Monde (`chantiers\3D`, f7c1332) : `pyramide.py`, `generer.py` (`decouper`, en-tête de `altitude.json`, `lire_maitre`), `config/monde.toml`, fiches `le_havre`, `port_2000`, `seine_estuaire`, `base` ; MNT des maîtres et de la base.
### Documents utiles
- OSM Wiki, « Slippy map tilenames » ; GDAL, modèle de données raster (calage au centre de maille).
