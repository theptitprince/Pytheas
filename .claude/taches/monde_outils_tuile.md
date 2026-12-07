Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, branche `chantier/3D`. Pars de son dernier commit (cellules des fenêtres de base). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`.

À lire d'abord, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\` : `monde_raccord_256_174.md`, `monde_plusieurs_bases.md`, `monde_seine_eau_maree.md`, `monde_cellules_bases.md`. Puis `docs/30_monde.md` § 7.5 et § 7.12.

Avant d'avancer à la tuile 9/256/175, l'outil doit pouvoir refaire une tuile sans laisser de fente, et ses contrôles doivent aller au bout.

## À faire
1. **`monde --tuile`** ne refait pas les voisines Sud, Ouest et Sud-Ouest d'une tuile changée : leurs bords de `terrain.glb` restent aux anciennes hauteurs, d'où la fente de 50 m sur 16 km vue au niveau 11 (journal du raccord). Fais que `--tuile` refasse aussi les tuiles dont le bord dépend de la tuile changée, à tous les niveaux, et dis lesquelles.
2. **Contrôle des bords de `terrain.glb`** : ajoute à `monde --controle` un contrôle qui compare, pour chaque paire de tuiles voisines de même niveau, les sommets du bord commun. Il doit échouer sur une fente. Prouve-le : rejoue la fente d'avant le raccord (une tuile périmée) et montre que le contrôle l'arrête.
3. **`monde --controle` doit aller au bout.** Il s'arrête sur `controler_ouvrages` : 106 écarts à l'ancien découpage de Pytheas, déjà là avant (`ouvrages.glb` et `flottants.glb` inchangés). Trouve d'où ils viennent. Si la référence n'est plus la bonne, prends la bonne. Si un écart est réel, dis-le. N'efface aucun écart sans cause écrite.
4. **Plusieurs bases par tuile** :
   - `bati.py` (vers la l. 364) s'arrête quand il y a plusieurs bases ;
   - `urbanisme.py` (vers la l. 135) ne prend que la première ;
   - `visibilite.py` les lit dans l'ordre alphabétique, pas dans celui de `base = [...]`.
   Fais lire la mosaïque de `grilles._bases` partout, dans l'ordre de la liste.
5. **Chaîne** : `monde` en entier, deux passes aux mêmes octets, `monde --controle` au bout, puis `donnees_moteur --monde`, `recette --monde`, `paquet --monde` et preuve. Recette CONFORME, preuve passée. Les cellules ne changent pas. Si des tuiles changent, dis lesquelles et pourquoi.

Ne touche pas à `docs/`. Aucun téléchargement. N'écris que dans ta copie et le scratchpad. Lance tout en avant-plan, sauf `monde` en entier (environ 16 min, au-delà de la limite d'un appel) : celui-là en arrière-plan, par un script à garde `if __name__ == "__main__":`, sans quoi ses processus se démultiplient (journal `monde_cellules_bases.md`). N'arrête que tes propres processus.

**Commit** sur `chantier/3D`, une fois les contrôles passés :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — outils de tuile : » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ;
- en-tête ETDEL sur tout fichier neuf.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_outils_tuile.md`, 15 lignes au plus :
- les voisines refaites par `--tuile` ;
- le contrôle des bords, et sa preuve sur la fente ;
- la cause des 106 écarts ;
- les trois outils à plusieurs bases ;
- monde, recette, preuve ;
- le commit.

Termine par les références. Réponse finale : cinq lignes.
