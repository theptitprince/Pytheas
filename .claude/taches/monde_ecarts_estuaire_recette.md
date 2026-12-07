<!-- ETDEL © 2026 — tâche monde_ecarts_estuaire_recette (diagnostic, lecture seule) -->
# Diagnostic : écarts de l'estuaire relevés par la recette complète

Tu tournes sans personne pour te répondre : ne pose aucune question. **Lecture seule** : tu n'écris que ton rapport. N'écris rien dans `build\`. Ne relance ni la chaîne ni la recette. Ponytail ultra.

## Cadre
- **Copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_seine`, tête 792a3dd. L'estuaire n'est plus exempté dans `INCOMPLETS`.
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
- **Lecture seule aussi** : `chantiers\seine` et `chantiers\3D`.
- **Consignes** : `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md`, § 7.10.5 (classes d'écarts admis A à F), § 7.12.1 (contrat des grilles, question 27), § 7.3.4 (obstacles).

## Constat
Le journal est `build\recette\manche\journal_ecarts.csv`, lignes « relevé par la recette ». La recette donne « NON CONFORME : 2 contrôles en échec sur 469, 3 écarts », tous dans seine_estuaire :
1. **Obstacles du maître dans obstacles.json** : « SES-OBSTRN-0001 : 0.10 m sous le fond livré ». Hauteurs au-dessus du fond livré de −0,10 à 2,89 m. Fichier indiqué : `outils/monde_3d/donnees_moteur.py`.
2. **Fonds : profondeur de la carte ≤ profondeur du fond** :
   - dérivés : DRVAL1 plus profond que le fond sur 211 mailles, jusqu'à 11,69 m, là où le niveau 13 répond ;
   - cellule : même écart sur 210 mailles.
   C'est le côté non sûr : la carte annonce plus d'eau qu'il n'y en a.

## Questions, pour chaque écart
1. **Où** : positions, tuiles, niveau qui répond. Pourquoi le niveau 13 répond-il là ? Pas de tuile de 15 écrite, ou maille hors du contour de l'estuaire ?
2. **Source** de la valeur fautive : MNT du maître, grille agrégée du 13, base, autre maître ; DRVAL1 de quelle DEPARE ; cote de l'obstruction (VALSOU ou autre) face à quel fond.
3. **Existait-il déjà** dans chantier/seine ou chantier/3D ? Il était alors masqué par l'exemption.
4. **Case** :
   - une classe admise du § 7.10.5 (laquelle, avec quel seuil) ;
   - l'outil ou la fusion (quel fichier et quelle ligne ; correction proposée et octets qui changeraient) ;
   - le maître (ce qu'ETDEL aurait à trancher, chiffré).
   N'oublie pas que le côté non sûr n'est admis par aucune classe.
5. Aucun seuil relevé, aucune exemption remise, aucune retouche du maître proposée comme sortie.

## Rapport
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_ecarts_estuaire_recette.md` :
- 25 lignes au plus ;
- chemins `fichier:ligne` ;
- références à la fin.

Réponse finale en quatre lignes.
