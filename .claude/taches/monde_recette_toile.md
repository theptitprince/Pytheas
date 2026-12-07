Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_recette` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_recette.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (branche `chantier/3D`). Lis dans `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` le § 7.12.1, « Grilles du relief et des fonds », en entier : le point « Eau de la base et toile au contour des maîtres » est la règle à appliquer. Lis aussi le compte rendu `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_recette_base_hors_contours.md`.

## But
La recette (`outils/monde_recette/recette.py`, « Fonds du monde » : `de_la_base` et la seconde écriture de la règle des grilles, vers les lignes 1602–1612, 1659–1680, 1704) doit suivre la nouvelle règle : eau de la base par le polygone `LNDARE_A`, toile aux niveaux 15 et 13, comparaisons à la PM95 en float32. **Écris-la d'après le texte du contrat, sans lire `outils/monde_3d/grilles.py`** ; elle doit retrouver les grilles de `build/monde/tuiles/` au bit. Si un point du contrat ne suffit pas à retrouver le bit, dis lequel et ce qui manque au texte : c'est le contrat qu'on corrige, pas ta lecture qu'on ajuste à la sortie. Ajoute à `preuve.py` un défaut sur un nœud de toile (relevé de 10 cm). Le plus petit changement ; aucune tolérance baissée.

**Fichiers** : `recette.py`, `preuve.py`. Aucun commit, aucun téléchargement ; `build/` lu seulement ; aucun outil de production lancé. Les grilles de `build/monde/tuiles/` sont à jour ; l'index, les `.glb` et le manifeste ne le sont pas encore : la recette complète peut s'arrêter sur « Monde livré » (fichiers ou version), c'est attendu ; éprouve « Fonds du monde » et le contrôle carte ≤ fond de la base, qui doit relever 0 maille.

Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis `chantiers\3D`.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_recette_toile.md`, 20 lignes au plus : lignes changées, sortie réelle, ce qui manque au contrat s'il manque quelque chose, douteux, références. Ta réponse finale : cinq lignes au plus.
