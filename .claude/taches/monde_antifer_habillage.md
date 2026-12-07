Règle de travail (ponytail ultra, consigne d'ETDEL) : le plus petit changement complet ; l'existant se réemploie avant tout code neuf ; rien d'ajouté qui ne soit demandé ; toute part de la demande que le besoin ne justifie pas se conteste avant d'être faite ; le compte rendu finit par ce qui n'a pas été fait ou vérifié. Règles et décisions d'ETDEL appliquées à la lettre, partout : aucune exception codée pour un lieu ; un écart au réel se note comme écart connu ; ne se signalent que deux règles qui se contredisent ou une impossibilité physique.

Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md` ; consigne : `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md`, § 7.8.1 étape 10, § 7.8.4, § 7.9 (charte), § 7.9.3). Tu travailles pour l'orchestrateur d'Antifer, dans la copie `D:\CLAUDE_CODE\_SIMU\chantiers\antifer` (dépôt Monde, branche `chantier/antifer`). Lis d'abord les tâches et journaux de l'habillage du Havre et de Port 2000 (`.claude\taches\monde_le_havre_habillage_3d.md`, `monde_port_2000_habillage_3d.md` et leurs journaux), la table `[habillage]` de `config/zones/port_2000.toml` (ton modèle), puis `.claude\taches\journal\monde_antifer_niveaux.md` (monde d'Antifer, limites). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8` ; jamais `python` ni `py` nus ; scripts dans `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\585efc35-1b0d-4d18-ba87-2923ceaec773\scratchpad\antifer\habillage\`. Ce qui dure plus de 10 min se lance en arrière-plan. N'arrête que tes processus. Aucun commit. Le maître et les gels ne bougent pas.

## But
Étape 10 sur Antifer, à la lettre de la procédure et comme à Port 2000 : table `[habillage]` de `config/zones/antifer.toml` (sol dessiné par classes, couleurs mesurées sur la BD ORTHO, chaussées et parcs d'OSM ; `niveau_ortho` mesuré par la même méthode ; mobilier des quais : bollards et défenses à moins de `accostage_m` d'un poste, l'espacement des défenses lu sur la BD ORTHO à 20 cm s'il se voit, sinon la valeur de l'outil `# ESTIME`). Décor non cartographié : les bras de chargement de l'appontement (fiche : « décor de l'étape 10, aucune source ne les décrit ») n'entrent que si la bibliothèque d'ETDEL a un modèle qui convient, placé d'après la BD ORTHO à 20 cm comme les portiques de Port 2000 ; sinon ils sont listés comme non faits, sans rien modéliser de zéro.

## À faire
1. `[habillage]` d'Antifer, chaque valeur avec sa source ou `# ESTIME` et sa méthode. Rien d'autre dans la fiche.
2. Monde : ne refais que les tuiles d'Antifer, par l'outil (`monde --tuile` ou complet, selon la règle des journaux de la voie : palette du sol sur emprise fixe). Puis `donnees_moteur --monde`, `monde --controle`, `paquet --monde --controle`, `recette --monde`, `preuve --monde`.
   - Les tuiles du Havre, de Port 2000, de l'estuaire et des fenêtres de base gardent leurs octets : compare-les au monde de départ, dont tu prends les SHA-256 avant de commencer. Seules les tuiles d'Antifer et leurs parents peuvent changer.
   - Si le sol hors des contours autour d'Antifer reste aux seuils du Havre (`HORS = le_havre`, limite connue, question 59), ne le change pas : dis-le.
3. Vues pour ETDEL dans `D:\CLAUDE_CODE\_SIMU\captures\antifer\habillage\` : images du sol d'Antifer (avant et après), planche du mobilier des postes.

## Compte rendu
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_antifer_habillage.md` :
- le diff de la fiche ;
- la version du monde ;
- les tuiles changées et leur motif ;
- la sortie réelle de la recette et de la preuve ;
- les vues ;
- les fichiers non suivis nés de ce travail ;
- ce qui n'a pas été fait ou vérifié ;
- puis la liste des références (documents utilisés, puis documents utiles).
