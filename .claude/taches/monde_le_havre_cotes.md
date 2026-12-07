Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`, et les documents qu'elle cite (dans `docs/30_monde.md`, surtout § 7.3.4, § 7.6.2, § 7.6.4 et la question ouverte 11). Tu travailles pour l'agent principal, dans la copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (branche `chantier/3D` du dépôt Monde). **Tu ne modifies rien d'existant** : ni le maître, ni la fiche, ni les outils (d'autres tâches y travaillent en ce moment). Tu n'écris qu'un script d'audit nouveau, `outils/monde_s57/audit_cotes.py`, et dans `build/apercus/le_havre/` et `build/rapports/`.

## But
ETDEL doute des hauteurs de certains ouvrages du Havre face à la marée : à la pleine mer de vive-eau du simulateur (+3,15 m sur le niveau moyen), la digue Charles Olsen (`LHV-LNDARE-0034`, +3,00 m) et deux quais (`LHV-SLCONS-0021`, +3,10 m, et `LHV-SLCONS-0034`) sont couverts ou à fleur d'eau, ce qui n'est pas vraisemblable. Il se demande si le zéro du LiDAR est le bon. Dis d'où vient l'écart et propose des cotes corrigées, sans les écrire.

## Ce qu'on sait
- Le LiDAR HD est en altitudes NGF-IGN69, repère fixe, pas un niveau de marée. La fiche le ramène au niveau moyen par `nm_ign69 = 0,585` (SHOM, Références Altimétriques Maritimes 2025, site « Le Havre » : ZH à −4,375 m IGN69, NM 4,96 m au-dessus du ZH ; PMVE 8,00 m, PHMA 8,56 m au-dessus du ZH). Vérifie cette conversion par un moyen indépendant : la cote que le LiDAR donne à l'estran, au trait de côte et à des quais dont la hauteur se trouve dans une source ouverte citée.
- `outils/monde_s57/squelette.py` cote chaque ouvrage par la **médiane** des altitudes du LiDAR (MNT du sol à 1 m) sur son emprise : sur une digue étroite à talus, la médiane tombe sous la crête.

## À livrer
1. Pour chaque quai, digue, épi et terre-plein coté du maître (et l'épi `LHV-SLCONS-0035`, sans cote) : sa cote au maître ; les altitudes du LiDAR sur son emprise, MNT et MNS (`Monde\sources\telechargements\ign_lidar_hd_le_havre\{mnt,mns}\le_havre.bil`) : médiane, quantiles 75, 90 et 95 %, maximum ; sa largeur ; la cote de crête que tu proposes et la règle qui la donne (la même pour tous les ouvrages d'une même nature, justifiée : par exemple un quantile haut du MNT le long de l'axe pour une digue, la médiane pour un terre-plein) ; l'écart à la cote du maître.
2. La même table en cotes marines (au-dessus du zéro hydrographique réel : cote NM + 4,96) pour qu'ETDEL la compare à ce qu'il connaît, avec la revanche de chaque ouvrage au-dessus de la PMVE réelle (8,00 m), de la PHMA réelle (8,56 m) et de la pleine mer de vive-eau du simulateur (+3,15 m NM), cote du maître puis cote proposée.
3. La réponse à la question d'ETDEL : le zéro est-il bon (résultat de la vérification indépendante, en centimètres) ; quels ouvrages sont sous-cotés par la méthode, de combien ; lesquels sont réellement bas (cales, quais de pêche, pontons fixes).
4. Un profil en travers de la digue Charles Olsen et de la digue Augustin-Normand (MNT, MNS, cote du maître, cote proposée, niveaux de marée), dans `build/apercus/le_havre/cotes_profils.png`, et la table en `build/rapports/le_havre_cotes.md` (avec sa liste de références à la fin). Regarde le profil toi-même.
5. Ce que la correction demanderait : objets et champs à changer au maître (c'est une retouche du squelette gelé, à faire valider par ETDEL), et ce qui devrait changer dans `squelette.py` pour les zones suivantes.

## Règles
Python de Monde : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`. Rien n'est inventé : chaque valeur avec sa source ou `# ESTIME` et sa méthode. En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; aucune mention de l'outil de développement. Le moins de code possible. **Aucun commit.** Aucun téléchargement. N'ouvre aucune fenêtre.

## Compte rendu, 30 lignes au plus
La vérification du zéro ; la table abrégée (ouvrage, cote du maître, cote proposée, revanche à la pleine mer de vive-eau avant et après) ; la règle proposée par nature d'ouvrage ; ce que tu vois sur les profils ; ce qui est douteux ou non vérifié.
