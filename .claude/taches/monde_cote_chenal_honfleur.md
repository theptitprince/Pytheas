<!-- ETDEL © 2026 — tâche monde_cote_chenal_honfleur (diagnostic, lecture seule) -->
# Diagnostic : cote du chenal dragué SES-DRGARE-0005 dans le monde fusionné

Tu tournes sans personne pour te répondre : ne pose aucune question. **Lecture seule** : tu n'écris que ton rapport. Ne lance aucun outil qui écrit dans `build\`. Ne relance pas la chaîne du monde. Ponytail ultra.

## Cadre
- **Copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_seine`, branche `chantier/fusion_seine`, tête d3ca289. Son `build\` est celui de la chaîne qui vient de finir.
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
- **Lecture seule aussi** : `chantiers\seine` et `chantiers\3D`.

## Constat
La recette du monde (`outils.monde_recette.recette --monde`) n'a qu'un échec sur 458 contrôles. Il est dans le contrôle « Cotes » de seine_estuaire, au journal `build\recette\manche\journal_ecarts.csv` :
« SES-DRGARE-0005 : grille physique à 3.38 m de sa cote (-10.59 m) sur son emprise ».

SES-DRGARE-0005 est le chenal de Rouen, de 612 430 au pont, à 6,3 m. Il a été entré par décision d'ETDEL ; voir le journal `.claude\taches\journal\monde_seine_reprise_fonds.md`, ligne 16. C'est la première fois que ce contrôle juge l'estuaire dans le monde en tuiles.

## Questions
1. Où est la maille à 3,38 m de la cote : position, niveau de tuile, et lequel des deux est le plus profond (grille ou cote) ?
2. Quelle source donne cette maille dans la grille ? Ce peut être :
   - le MNT du maître seine_estuaire ;
   - une autre zone, par le rang ou le contour ;
   - la base ;
   - une maille à cheval sur le contour.
3. Combien de mailles dépassent la tolérance de 5 cm, et comment se répartissent les écarts ?
4. La cause est-elle dans la fusion, ou déjà dans la branche seine ? Exemples de cause dans la fusion : la voie ouest, la marée, un rang.
5. La cause est-elle dans le maître : un MNT non dragué à la cote de la DRGARE, une emprise débordant du contour ? Ou dans l'outil : grilles, monde, recette ?
6. Quelle correction proposes-tu, et dans quel périmètre ? Un maître de zone fine relève d'une décision d'ETDEL (gel) : ne propose aucune retouche de sortie. Dis aussi quels octets changeraient.

## Rapport
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_cote_chenal_honfleur.md` :
- 25 lignes au plus ;
- chemins `fichier:ligne` ;
- références à la fin.

Réponse finale en trois lignes.
