Règle de travail (ponytail ultra, consigne d'ETDEL) : le plus petit changement complet ; l'existant se réemploie avant tout code neuf ; rien d'ajouté qui ne soit demandé ; toute part de la demande que le besoin ne justifie pas se conteste avant d'être faite ; le compte rendu finit par ce qui n'a pas été fait ou vérifié. Règles et décisions d'ETDEL appliquées à la lettre, partout : aucune exception codée pour un lieu ; un écart au réel se note comme écart connu ; ne se signalent que deux règles qui se contredisent ou une impossibilité physique.

Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_recette` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_recette.md` ; consigne : `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md`, § 7.5, § 7.8.1 étapes 9 à 11, § 7.10). Tu travailles pour l'orchestrateur d'Antifer, dans la copie `D:\CLAUDE_CODE\_SIMU\chantiers\antifer` (dépôt Monde, branche `chantier/antifer`, tête `3fa9cea`, fusion de `chantier/3D` à 494a3ca). Lis d'abord `.claude\taches\journal\monde_antifer_habillage.md` et `monde_antifer_niveaux.md`. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8` ; jamais `python` ni `py` nus ; scripts dans `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\585efc35-1b0d-4d18-ba87-2923ceaec773\scratchpad\antifer\remise\`. Ce qui dure plus de 10 min se lance en arrière-plan. N'arrête que tes processus. Aucun commit. Ne touche jamais `chantiers\3D` ni les autres copies. Maîtres, fiches et gels ne bougent pas.

## But
Le monde `manche` de la copie, refait en entier depuis la tête de la branche, Antifer compris. Recette du monde CONFORME sans assouplissement, preuve faite. C'est ce monde qui est remis à « monde ».

## À faire
1. **Cellules et dérivés de la base.** Copie depuis `chantiers\3D\build\` (lecture seule, au repos : monde ad968053e043) les MNT, dérivés et cellules des fenêtres de `[maitres]` qui manquent ou diffèrent dans la copie, dont les neuves `base_hague`, `base_large_hague` et `base_large_berck` (XX3HAGUE, XX3LHAGU, XX3LBERK). Exception : `antifer`, `le_havre` et `base_bessin`, qui restent tels quels (la correction des isobathes, 59fb4e3, est à reprendre par « monde » pour les deux dernières). Donne la liste copiée.
2. **Chaîne complète** dans l'ordre de l'outil : `grilles` (non relancé depuis 010b77c : 46 tuiles de 11 et 11 de 9 listées, 35 et 7 produites), puis `monde`, `donnees_moteur --monde` (deux passes aux mêmes octets), `monde --controle`, `paquet --monde --controle`, `recette --monde`, `preuve --monde`.
3. **Trois points laissés par l'habillage**, cause établie pour chacun, correction seulement si elle est au plus court et dans l'outil en cause :
   - l'échec « maillages du bâti valides » de `generer --zone antifer` : quel maillage et pourquoi ; la référence `build/ancien_decoupage/antifer` en sort-elle juste ?
   - l'échec « Fonds du monde » (11/1031/694, 9/257/173, 9/254/175) : vient-il de `grilles` non relancé ? Il doit disparaître au point 2.
   - la sonde d'`ANT-OBSTRN-0002` en float32 dans `obstacles.json` (16.229999542…) : d'où vient-elle, et les autres obstacles l'ont-ils aussi ?
4. Si la recette reste NON CONFORME, ne l'assouplis pas : donne le contrôle, la cause et le correctif dans le maître ou l'outil, sans le faire s'il touche un maître ou un gel.

## Compte rendu
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_antifer_remise.md` :
- la version du monde ;
- les sorties réelles des commandes (code et résumé de chacune) ;
- la cause des trois points ;
- les tuiles d'Antifer et les fichiers hors d'Antifer qui changent par rapport à `chantiers\3D\build\monde`, avec le motif de chaque groupe (palette du sol lointain : 1/255, conséquence de la règle ; 13 `remarquables/bati_15_*` de la visibilité ; feux du gel 3 ; isobathes) ;
- les fichiers non suivis nés de ce travail ;
- ce qui n'a pas été fait ou vérifié ;
- puis la liste des références (documents utilisés, puis documents utiles).
