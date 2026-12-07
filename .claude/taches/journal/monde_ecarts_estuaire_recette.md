<!-- ETDEL © 2026 — journal monde_ecarts_estuaire_recette (diagnostic, lecture seule) -->
# Écarts de l'estuaire relevés par la recette complète (fusion_seine, 792a3dd)

Lecture seule ; brouillons dans le dossier temporaire de la session, rien écrit dans `build\`. Recalculé sur les dérivés : 211 mailles, 11,69 m, comme la recette. Les 210 mailles de la cellule n'ont pas été recalculées.

**Où, et pourquoi le 13.** Les 211 mailles et l'obstacle sont dans le contour de seine_estuaire. Partout, c'est le niveau 13 qui répond, parce que leurs tuiles de 15 ne figurent pas dans `tuiles_15` (`config/monde.toml:171-185`, liste validée par ETDEL). Aucune tuile de la liste ne manque à l'écriture.
- Douze tuiles de 15 sont en cause : 16392/11192 (28 mailles), 16393/11192 (52), 16394/11192 (8), 16396/11193 (16), 16403/11193 (20), 16404/11192 (3), 16407/11193 (3), 16408/11191 à 11193 (2, 4, 15), 16409/11191 (25), 16410/11191 (35).
- Le MNT du maître tient la carte partout : sur ces 211 mailles, carte − fond (MNT) ≤ −0,010 m.
- Le 13 vient de l'agrégation 2 × 2 de F5 (`outils/monde_3d/grilles.py:302-320`, § 7.12.1). Exception : 3 mailles (x 613 207 à 613 217, y 466 502, à 2,6 m du contour) ont un bloc F5 incomplet ; leur valeur vient de la base ou de la toile, c'est le raccord des questions 27 et 34.

**Écart 2, fonds.** Trois cas :
- **Bord du chenal dragué, 114 mailles.** SES-DRGARE-0004 (DRVAL1 6,1 ; 108 mailles) et 0005 (5,8 ; 6 mailles), de x 603 300 à 616 600. La maille de 5 m est dans le dragage, le centre de 10 m dehors : le 13 prend la moyenne du bloc, moins profonde, jusqu'à 0,80 m.
- **Rive, 94 mailles.** La maille de 5 m est en eau, mais le bloc est à terre en majorité, au-dessus de la PM95 (3,15 m). Les objets du maître sous ces mailles : côte naturelle (SES-COALNE-0005 à 0010 et leurs LNDARE), épi en enrochement SES-SLCONS-0022 (DEPARE −8 à 0, jusqu'à 2,04 m), pied d'enrochement SES-SLCONS-0013 (CATSLC 8) et socle du pont de Normandie SES-LNDARE-0032 (DEPARE 2-5, jusqu'à 11,69 m à x 615 212, y 465 438 : la crête de l'ouvrage se lit à son pied).
- 3 mailles où le 13 est en eau mais moins profond.

**Écart 1, SES-OBSTRN-0001.** Position x 612 287,17, y 465 579,35, tuile 15/16403/11193 non listée, dans SES-DRGARE-0004.
- VALSOU vaut 6,2 m : la source est à 7,47 m, et `outils/monde_s57/navigation.py:407-412` l'a remontée au-dessus du MNT (6,40 m).
- Le 13 y est plat à ZH − 6,1 = −10,89 m (dragage « jamais moyenné », § 7.12.1). L'obstacle est à −10,99 m, donc 0,10 m sous le fond livré.
- `donnees_moteur.py:206-208` recopie fidèlement ZH − VALSOU : ce fichier n'est pas en faute.

**Déjà là ?** Oui, mais masqué. Dans chantier/3D, `grilles.py` et `tuiles_15` sont identiques à fusion_seine, et seine_estuaire était exempté de carte_fond et d'obstacles (`chantiers\3D\outils\monde_recette\recette.py:101`). Il y était à l'étape 4 : ni dérivés, ni OBSTRN. Dans chantier/seine, le maître a le même MNT, OBSTRN-0001 à 6,2 et les dragages à 6,1 et 5,8. 792a3dd retire l'exemption, et seulement elle (4 lignes).

**Case.** Aucune classe : A à F visent la base, et le côté non sûr n'est admis par aucune. Les outils appliquent leur règle à la lettre. Le maître tient la carte. C'est donc le **contrat** : un maître au pas de 5 m (XX5SESTU) lu au 13 dans son contour. Le § 7.5.2 veut le chenal dragué en pleine eau au 13 (ETDEL, 17/11/2026), et sa règle 1 interdit qu'un bord 15/13 coupe un chenal. À trancher par ETDEL :
- **Chenal et obstacle** (rien n'est chiffré au-delà des comptes ci-dessus) :
  - (c1) Au 13, un bloc dont une sous-maille est dans un DRGARE est plat à sa cote. Les sous-mailles hors dragage gagnent au plus 0,80 m de profondeur, côté sûr. Les tuiles de 13 de l'estuaire changent ; celles du Havre et de Port 2000 près de leurs dragages ne sont pas vérifiées.
  - (c2) Pour l'obstacle seul : un dragage au 13 à la plus profonde des cotes, ZH − DRVAL1 ou min(F5) du bloc (ici 6,40 ; obstacle à +0,20 m).
  - (c3) Borner VALSOU au fond livré, soit 6,0 : un danger fictif au-dessus du dragage entretenu. À écarter.
- **Rive** :
  - (r1) Tuiles de 15 le long des rives en cause, ajoutées à la liste (règle 4 du § 7.5.2 ou nouvelle). Octets non chiffrés : ouvrages et bâti passent au niveau le plus fin, la mère de 13 et les voisines se refont.
  - (r2) Changer la règle de majorité du 13 dans le contour d'un maître. Cela réécrit toutes les tuiles de 13 des maîtres.

Références : `build\recette\manche\journal_ecarts.csv:2-4` ; `outils/monde_recette/recette.py:655-668, 1009-1071, 1501-1510` ; `outils/monde_3d/grilles.py:29-34, 302-320, 370-386` ; `outils/monde_s57/navigation.py:396-418` ; `outils/monde_3d/donnees_moteur.py:206-208` ; `config/monde.toml:132-185` ; `docs/30_monde.md` § 7.5.2 (règles 1, 4 et 5), § 7.10.5, § 7.12.1, questions 27 et 34.
