<!-- ETDEL © 2026 — tâche constats_brighton_tuile (agent monde_recette, étude seule) -->
# Deux constats à expliquer, sans rien changer

Lis d'abord le cadre : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_cadre_30_11.md`. Ici, **étude seule** : tu n'as pas de copie à toi, tu ne lis qu'en lecture seule, et tes scripts vont dans un dossier temporaire.

1. **Brighton.** La grille du serveur donne 9,03 m en un point où la DEPARE de XX3BRIGH dit 10 à 20 m (DRVAL1 10). La carte est donc 1 m plus profonde que le fond que lit le moteur. L'ECDIS montre des sondes de 7,6 et 9,8 m à moins de 1 M. Détail dans `.claude\taches\journal\recette_monde_final_g3.md`.
   - Quel niveau de grille lit le moteur à ce point (9 ou 11), et comment il est agrégé depuis le MNT de 25 m.
   - Ce que juge exactement le contrôle « carte jamais plus profonde que le MNT » (recette et `derives`) : le MNT de 25 m ou la grille du moteur.
   - Lequel est juste : la carte, ou la grille. Et le remède, dans quel outil.
   Sources : `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_seine\monde_D` et `build`, et `maitres\base_brighton`.
2. **Tuile 15/16397/11163 du Havre.** Sa `terrain.glb` diffère entre le monde complet de la voie est (f99e7c9b, dans `chantiers\manche_angl_est\build`) et celui de nos chaînes A et C (b29155bc). Son `altitude.bin` est le même, et l'écart porte sur le contenu (20 octets de plus, plus de sommets ou d'indices). Trouve quelle entrée diffère entre les deux copies : dérivés, contour d'estran (Q59), maître qui répond, et laquelle des deux est juste.

Compte rendu : `.claude\taches\journal\constats_brighton_tuile.md`.
