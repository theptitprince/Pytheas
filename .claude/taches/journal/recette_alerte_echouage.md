<!-- ETDEL © 2026 — rapport : alerte echouage tardive (recette F3) -->

# Alerte `echouage` tardive (recette F3)

Le délai vient d'un défaut de cohérence entre deux critères d'échouage. Le figeage retient la hauteur sous quille réduite du squat et de la bande, l'alerte seulement le fond moins le tirant d'eau. Aucun serveur relancé ; l'écart de 0,026 m est calculé, pas mesuré.

## 1. Instants (séance 2026-11-28_160824_manche_eflexer_maquette)

- **anomalies.jsonl :** `figeage`, cause `echouage`, objet « fond de 6.4 m », au pas 32958 (heure 659,16 s), vitesse normale 0,8258 m/s. `alerte_entree` `echouage` au pas 68540 (heure 1 370,80 s). Les deux sont dans ce fichier, pas dans `serveur.log`.
- **trace_etats.csv :** u passe de 0,8168 m/s (659 s) à 0,0 (660 s). La colonne `alertes` est vide jusqu'à la ligne 1373 (pas 68550, 1 371 s), où apparaît `echouage`. Elle y reste ensuite.
- **trace_fine.csv :** φ = −0,0438° et navire immobile à 1 370 s ; la trace ne contient ni hauteur d'eau ni `hsq`.
- **Écart :** environ 712 s entre le figeage et l'alerte.

## 2. Pourquoi le délai

- **Figeage** (`contacts.py:252-274`, appelé de `contacts.py:128`) : `hsq` = h_min − d − squat Barrass (vitesse relative à l'eau), puis moins ½·B·|sin φ| (`contacts.py:268`). Il fige si le résultat est négatif.
- **Alerte** (`publication.py:347` et `:487`, `fond["echouage"]`) : même `grandeurs_fond` (`petits_fonds.py:247`), mais sans le terme de bande. Le squat est calculé avec la vitesse de surface du pas courant. Une fois le navire figé, la vitesse est nulle et le squat tombe à 0.
- **Chiffres** (d = 6,4 m, B = 27,8 m, C_b = 0,6, φ ≈ −0,042°) :
  - bande : 13,9 × sin(0,042°) ≈ 0,010 m ;
  - squat à 0,826 m/s (1,6 nd), K borné à 1 : 0,6 × 1,6² / 100 ≈ 0,015 m.
  - Au figeage, la bande et le squat comptent pour 0,026 m dans le test, et l'alerte n'en voit aucun une fois le navire arrêté.
- **Déduction, non mesurée :** à 659 s, h_min − d valait entre 0 et environ 0,026 m. L'alerte n'est venue qu'à 1 371 s, quand la marée qui baisse a fait passer h_min − d sous 0 (la hauteur d'eau n'est pas journalisée).
- **En F2 :** les échouages étaient francs (fond bien au-dessus de la quille, 2,6 à 3,9 m/s, terre), donc les deux critères tombaient au même pas.

## 3. Conformité

- **Règle écrite :** `docs/10_physique.md:408` donne comme critère « hauteur sous quille publiée moins ½·B·|sin φ| < 0 ». `docs/10_physique.md:361` dit qu'une hauteur sous quille négative donne l'alerte `echouage` et que le navire est figé.
- **Défaut :** le code n'applique pas ces textes de la même façon aux deux endroits. Le figeage retire la bande, l'alerte non, et la hauteur sous quille « publiée » n'est pas celle du figeage une fois la vitesse tombée à 0.
- **Effet :** pendant 712 s le navire est figé sans alerte, l'instructeur et la cabine sont donc sans signal. Aucune règle écrite sur le délai de l'alerte : `docs/20_instruments.md` n'a pas de règle d'alarme sur ce point.
- **Correction possible, non faite :** l'alerte reprend le critère du figeage, ou reste levée tant que le navire est figé pour cause `echouage`.

## 4. Figeage à 6,4 m de fond pour d = 6,4 m, 0,83 m/s

- Conforme à la règle (échouage « à toute vitesse », `docs/10_physique.md:408`), mais seulement à la marge près : le fond n'était pas à 6,4 m exactement, mais à 6,4 m à 3 cm près.
- Le libellé « fond de 6.4 m » est l'arrondi à 0,1 m de h_min (`contacts.py:273`) et masque ce centimètre. Le point publié est le milieu du navire, pas l'endroit touché (remarque déjà au journal F2).
- La « vitesse normale » 0,83 m/s est la vitesse fond.
- Hors question : la remarque F2 n° 1 (fond à cinq points qui rate les creux entre les points de carène) s'applique aussi ici.

## Références

Documents utilisés :
- `D:\CLAUDE_CODE\_SIMU\Pytheas\enregistrements\sessions\2026-11-28_160824_manche_eflexer_maquette\` (anomalies.jsonl, serveur.log, trace_etats.csv, trace_fine.csv, session.json)
- `D:\CLAUDE_CODE\_SIMU\chantiers\recette\pytheas\serveur\contacts.py`
- `D:\CLAUDE_CODE\_SIMU\chantiers\recette\pytheas\serveur\publication.py`
- `D:\CLAUDE_CODE\_SIMU\chantiers\recette\pytheas\serveur\physique\petits_fonds.py`
- `D:\CLAUDE_CODE\_SIMU\chantiers\recette\navires\ferry_eflexer\navire.toml`
- `D:\CLAUDE_CODE\_SIMU\docs\10_physique.md` (§ 5.8, § 5.10)

Documents utiles :
- `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\recette_f2.md`
- `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\recette_f3.md`
- `D:\CLAUDE_CODE\_SIMU\docs\50_postes.md`
- `D:\CLAUDE_CODE\_SIMU\docs\20_instruments.md`
