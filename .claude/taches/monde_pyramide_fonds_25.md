Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md`, puis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, dans `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` le § 7.12.1, « Grilles du relief et des fonds » (le dernier point, « Fonds de la base pour le moteur, à 25 m », est la décision à appliquer), et le compte rendu `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_fonds_base_etude.md` (variante E). Tu travailles dans `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (dépôt Monde, branche `chantier/3D`, f8aaa6a).

## But
`outils/monde_3d/grilles.py` écrit en plus, dans chaque tuile de niveau 9, `fonds_25.json` et `fonds_25.bin` : le MNT de la base (`_mnt("base")`, mailles de 25 m) **tel quel, au bit près**, les mailles dont le centre est dans la tuile (même règle de possession que `altitude.*`), NaN ailleurs et là où la base n'a rien ; en-tête champ pour champ comme `altitude.json` (`pas_m` 25, `origine` sur le réseau de la base). Rien d'autre ne change : `altitude.*` aux mêmes octets à tous les niveaux, terrain, index et le reste inchangés. Le plus petit changement qui fait cela.

**Fichiers** : `outils/monde_3d/grilles.py` seulement. Si l'index (`monde.py`, « fichiers = ceux du dossier ») ou un contrôle d'un autre outil casse à cause du nouveau fichier, dis-le avec les lignes ; ne les change pas. Aucun commit, aucun téléchargement. Sorties sous `build/monde/tuiles/` seulement.

## Contrôles (`--controle`, par `assert`, en plus de ceux d'aujourd'hui)
- chaque maille du MNT de la base dans une seule tuile de 9, aucune manquante ; valeurs égales au MNT au bit près ;
- `altitude.*` des 228 tuiles aux mêmes SHA-256 qu'avant ta modification ;
- deux passes : mêmes SHA-256.

Lance toi-même `python -m outils.monde_3d.grilles --controle` (1 min environ). Ne lance ni `monde`, ni `donnees_moteur`, ni `paquet`. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis `chantiers\3D`.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_fonds_25.md`, 25 lignes au plus : lignes changées, sortie réelle des contrôles, taille des fichiers par tuile, ce qui casse ailleurs, puis les références. Ta réponse finale : six lignes au plus.
