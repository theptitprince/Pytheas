<!-- ETDEL © 2026 — compte rendu de la tâche monde_recette_base_hors_contours (agent monde_recette) -->
# Recette du monde : la base fait foi hors des contours (18/11/2026)
Copie `chantiers\3D` : seuls `outils/monde_recette/recette.py` (+27 −21) et `preuve.py` (+20 −1) modifiés ; rien commité ni téléchargé ; `build/` lu seulement (la recette complète, lancée une fois, a écrit son rapport sous `build/recette/manche`) ; aucune tolérance baissée.
## Changé
- `fonds_du_monde` : le champ F5 recalculé ne prend plus le MNT d'un maître que dans son contour (plus de second passage « premier MNT qui couvre ») ; hors des contours, 15 et 13 valent la base en bilinéaire « eau seule » (nœud dont la maille de 25 m qui le contient est ≤ PM95 : seules les mailles en eau comptent, poids renormalisés, sinon bilinéaire entier ; sur un côté de maille, la maille dont c'est le côté sud ou ouest) ; 11 et 9 inchangés (agrégation, sinon base agrégée).
- Écrite d'après le contrat (§ 7.12.1), sans lire `grilles.py`. L'écart dit « dont N là où la base fait foi (hors des contours des maîtres) » ; la mesure compte les mailles de la base par niveau.
- `preuve.py` : défaut « maille de 15 hors des contours prise dans le MNT d'un maître » (sans objet si aucun point ne s'écarte de plus de 1 cm).
## Éprouvé (`build/monde/` n'est plus l'ancienne règle)
- L'autre agent l'a réécrit pendant ma tâche : grilles de 12:06, 146 `altitude.json` sur 162 de l'index (16 absents, tuiles 15 de y 11184 et voisines) ; la recette complète s'arrête donc sur « Monde livré » et « Fonds du monde » (FileNotFoundError). Elle n'a pas pu être rejouée entière.
- Lecture sur les 146 grilles présentes (tuiles absentes écartées par un banc hors dépôt) : 0 écart aux niveaux 15, 13, 11, 9 et fonds_25 ; 507 797 mailles de 15 et 3 855 263 de 13 de la base, au millimètre. Ma première lecture (maille la plus proche, égalité au premier nœud) relevait 16 tuiles de 13 : corrigée sur le côté de maille.
- Ancienne règle émulée sur une copie (320 916 mailles de 15 hors des contours remises au MNT d'un maître) : 32 tuiles relevées, jusqu'à 13,49 m, chaque écart dit « là où la base fait foi ». Défaut de la preuve (1 maille, 0,64 m) relevé de même. `preuve --monde` non rejouée (monde incomplet).
## Douteux
- « En eau » = ≤ PM95 (terre : > PM95, comme l'agrégation) ; F5 pour le 13, 11 et 9 = MNT dans les contours seulement (bloc incomplet → base) ; mailles à moins de 1 mm d'un côté non jugées, comme avant.
## Références
### Documents utilisés
- `.claude/taches/monde_recette_base_hors_contours.md`, `monde_recette_fonds_25.md` (journal), `.claude/agents/monde_recette.md`, `CLAUDE.md` ; `docs/30_monde.md` § 7.5.2, § 7.10.1, § 7.12.1.
### Documents utiles
- OHI S-57 éd. 3.1, App. B.1 (DEPARE, DRVAL1, SOUNDG) ; PROJ, `lcc`.
