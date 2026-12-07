Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md` ; consigne : `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md`, § 7.3.4 (référentiel vertical, « un port, un zéro »), § 7.5, § 7.8.1 étapes 8 et 9, § 7.12.1, question ouverte 58). Tu travailles pour l'orchestrateur d'Antifer, dans la copie `D:\CLAUDE_CODE\_SIMU\chantiers\antifer` (dépôt Monde, branche `chantier/antifer`, tête `d81831b`). Lis d'abord la tâche précédente `.claude\taches\monde_antifer_monde.md` et son journal `.claude\taches\journal\monde_antifer_monde.md` : tu reprends là où elle s'est arrêtée. Ta référence : `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\585efc35-1b0d-4d18-ba87-2923ceaec773\scratchpad\antifer\ref_sha256.txt` (800 fichiers, monde 1c1ef0a3d43e).
Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8` ; jamais `python` ni `py` nus. Scripts à toi dans le scratchpad, sous `antifer\`. Ce qui dure plus de 10 min se lance en arrière-plan. N'arrête que tes processus. Aucun commit, aucun push, aucun repère. Le maître, le MNT maître et les gels d'Antifer ne bougent pas. Jamais `outils/monde_socle/maree_*.py`.

## Décision (orchestrateur d'Antifer et session « monde », 23/11/2026)
Antifer a son propre zéro, validé au gel 1 : ZH −4,56 et PM95 3,24. Le Havre, Port 2000 et l'estuaire ont −4,79 et 3,15. Dans une même zone fine :
- les outils de Monde prennent les niveaux (`zh`, `pm95`, `nm_ign69` s'il le faut) **du maître qui fournit la maille ou l'objet**, selon la règle d'attribution de l'étape 8 : maille dont le centre est dans un contour → ce maître ; sinon le premier maître par rang qui couvre la maille ; objet → le maître dont le contour le contient, sinon le plus ancien ;
- `monde.json` garde **un** ZH et **une** PM95 de référence, ceux du maître le plus ancien de la zone (−4,79 et 3,15). L'interface avec Pytheas et Phileas ne change pas ;
- la coupe du terrain au ZH (`monde.py:753`) reste au ZH de référence.
L'écart qui reste, le décor radar de Pytheas 9 cm trop bas sur Antifer, est déjà à la question 58 : ne touche à rien hors de Monde.

## Temps A : les outils, sans Antifer (puis arrêt)
1. Lève les assertions d'un seul ZH et d'une seule PM95 (`grilles.py:89`, `monde.py:118`, `monde.py:551`) en appliquant la règle ci-dessus partout où un maître convertit ses données. Le journal précédent et l'orchestrateur ont relevé : `grilles.py` (88-91, 99, 152, 217, 297, 453 : terre et eau à la PM95 de la maille), `monde.py` (118-120, 143, 375, 398, 409, 551-586), `outils/monde_3d/bati.py:351` (faîtage), `visibilite.py:82`, `sol.py:202, 217`, `bati_enrichi.py` (501, 622, 725), `donnees_moteur.py` (180, 303), `outils/monde_recette/preuve.py:253`, `recette.py`. Cherche les autres consommateurs (`grep` de `zh` et `pm95` dans `outils/monde_3d`, `outils/monde_recette`, `outils/monde_s57/paquet.py`). Change le moins possible ; garde la structure.
2. Réception, sur le `config/monde.toml` actuel, sans Antifer :
   - `monde` complet, puis `donnees_moteur`, puis `monde --controle`, puis `paquet --monde --controle` ;
   - les 800 fichiers doivent redonner **les mêmes SHA-256** que la référence, et la version 1c1ef0a3d43e ;
   - `pyramide --controle` doit passer, sauf l'assertion de l'ordre des rangs (`pyramide.py:312`), que la fusion de « monde » corrige. Dis si c'est la seule.
   Le moindre fichier différent arrête le temps A : dis lequel et pourquoi.
3. **Arrête-toi là** et rends le compte rendu du temps A. L'orchestrateur le relit, rejoue les contrôles et commite. Il te relance ensuite pour le temps B.

## Temps B : Antifer dans `embouchure_seine` (à la relance seulement)
Points 1 et 3 à 7 de `monde_antifer_monde.md`. La liste des tuiles est celle que tu as calculée à blanc : 44 de 15 et 10 de 13, envoyée à ETDEL, à appliquer en attendant sa validation. En plus :
- **objets hors des tuiles de 15** : le phare du cap d'Antifer, les feux de l'alignement à terre, le château d'eau 130 et les amers hors du patch tombent dans l'anneau de 13 ou au 11. Vérifie que chacun est construit avec son modèle et à sa hauteur (au Havre, il a fallu une tâche pour les feux hors du patch : `monde_le_havre_feux_hors_patch_3d.md` et son journal). Ce qui ne l'est pas se dit ;
- **tuiles existantes aux mêmes octets**, sauf celles qui couvrent Antifer et leurs parents. Chaque tuile changée est listée avec son motif ;
- **vues** : dans `D:\CLAUDE_CODE\_SIMU\captures\antifer\monde\`, des vues du monde à hauteur de passerelle prises avec le moyen des tâches de la pyramide (cherche-le dans leurs journaux). S'il n'en existe pas hors de Godot, dis-le, sans créer de lanceur.

## Compte rendu
Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_antifer_niveaux.md`, une partie par temps :
- les outils communs changés, **fichier par fichier, avec ce qui change** (la remise à « monde » le demande) ;
- les sorties réelles des contrôles, les SHA-256 comparés, la version du monde ;
- pour le temps B : tuiles changées et leur motif, objets hors des tuiles de 15, recette et preuve, fichiers non suivis à recopier ;
- puis la liste des références : documents utilisés, puis documents utiles.
En-tête « ETDEL © 2026 — » sur tout fichier neuf de code.
