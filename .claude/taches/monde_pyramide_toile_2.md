Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (branche `chantier/3D`, ca234c9 ; `outils/monde_3d/grilles.py` porte la toile, non commitée). Lis les comptes rendus `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_toile.md` et `monde_pyramide_controle_pm95.md` (scripts du contrôle dans `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\2019d350-6900-4e98-bde0-12f06637eeaa\scratchpad\controle\`).

## Ce que le contrôle a trouvé
- `grilles.py` juge eau ou terre de la base contre la constante PM95 = 3,15 m (lignes 210, 244, 249, 387, 390), alors que le MNT de la base est à la PM95 **locale** (2,72 à 3,77 m, `maree/PM95`) et que sa carte (`derives.py` 264, 290, 301) juge par le polygone `LNDARE` du maître de la base. 32 mailles sur 98 divergent ; c'est la cause des 15 mailles où la carte est plus profonde que le fond (0 avec la PM95 locale).
- La toile prend 40 bords `LNDARE` pour de l'eau et creuse 19,0 ha (15) et 49,4 ha (13) de terre de la base ; elle creuse aussi des plans d'eau intérieurs de la base, posés à la PM95 locale (bassins sans maître), jusqu'à 1,2 km du contour.
- 10 962 mailles de maîtres à f32(3,15) comptent « terre » en float64 : comparaisons à faire dans le type de la grille.

## But : le plus petit changement de `grilles.py` qui corrige ces trois points
1. Eau ou terre de la base : la même règle que sa carte (le polygone `LNDARE` de son maître, ou la PM95 locale si tu montres qu'elle donne le même partage ; dis lequel et pourquoi), partout où `grilles.py` juge la base.
2. Toile : seulement au bord de la mer, jamais sur un bord `LNDARE` ni dans un plan d'eau de la base posé à sa PM95 locale (bassin sans maître).
3. Comparaisons à la PM95 dans le type de la grille (float32), sans changer les mailles des contours ni `fonds_25`.
Ne règle pas les 164 côtés de 13 à cheval sur le contour de `seine_estuaire` : ils attendent la reprise de ce maître.

## Contrôles (`--controle`, par `assert`, ceux d'aujourd'hui restent)
Contours au bit, `fonds_25.*` aux mêmes SHA-256, aucune maille de `DRGARE_A` changée, aucun nœud de toile sur un bord `LNDARE` ni dans un plan d'eau à la PM95, deux passes aux mêmes SHA-256 ; et si `build/derives/base/derives_u3.gpkg` manque, l'outil s'arrête avec un message clair. Puis mesure, comme le contrôle : mailles où la carte de la base est plus profonde que le fond (attendu : 0), marche au contour au 15 et au 13 (médiane, p95, max, > 1 m), surfaces changées de plus de 1 m face à la base, tuiles touchées.

Lance `python -m outils.monde_3d.grilles --controle` toi-même ; ni `monde`, ni `donnees_moteur`, ni `paquet`. Tu ne modifies que `grilles.py` ; aucun commit, aucun téléchargement. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis `chantiers\3D`.

**Écris en plus la règle exacte de la toile**, telle que codée, pour le contrat (bord, marche, L, pente, poids, départage à égalité de distance, source du plancher, test eau ou terre), en 12 lignes au plus, à la fin de ton compte rendu sous le titre « Pour le contrat » : la recette la réécrira d'après ce texte, au bit.

## Compte rendu
À la suite, sous un titre « Seconde passe », dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_toile.md`, 30 lignes au plus plus « Pour le contrat ». Ta réponse finale : six lignes au plus.
