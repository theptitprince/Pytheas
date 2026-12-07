Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `environnement` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\environnement.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\maree_monde`, branche `chantier/maree_monde`, coupée de `chantier/pyramide` (a3ec2a5) : sur cette branche, le serveur charge le monde en pyramide de tuiles. Python : `.venv\Scripts\python.exe` de la copie.

## À lire d'abord
- `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`.
- `docs/00_cadre.md` § 4.5 (contrat des modules) et § 4.8 (déterminisme).
- `docs/10_physique.md` § 5.8 (marée VE et ME, courant, plans d'eau à régime propre) et son À faire 0.28.0.
- `docs/30_monde.md` § 7.3.4, § 7.5.2 (cours d'eau et plans d'eau), § 7.6.6, § 7.7 (marée) et § 7.12.
- Dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\`, `monde_seine_eau_maree.md`, et surtout son point « Moteur ».

## Ordre et décisions d'ETDEL
- 21/11/2026 : « Ouvre côté Pytheas le chantier de la marée et du courant du fleuve. »
- Le modèle est décidé (10/11/2026, § 7.7) : VE et ME en boucle de 12 h 25, six termes, coefficient par interpolation, heure-marée depuis la PM de Brest, sans date.
- Cours d'eau (21/11/2026, § 7.5.2) : seule la partie naviguée en commerce par des navires de 50 m est simulée ; le reste est du décor qui suit la marée, sans courant.
- Plans d'eau tenus par une écluse : régime propre, `plans_eau.json` (document 10 § 5.8).

## Constat
- Monde a déjà les grilles de la mer : `D:\CLAUDE_CODE\_SIMU\chantiers\3D\maree\` (`VE`, `ME`, `ZH`, `PM95`, `ports.json`), avec `evaluation.py` qui évalue un point et doit passer dans `maree.py`. Lecture seule : un autre agent travaille dans cette copie.
- Le code de J12 (`_charger`, `maree_modele` : marée harmonique datée et atlas) n'est employé par aucune zone : `essai` n'a pas de `[maree]`. Le document 10 (À faire 0.28.0) prévoit de le retirer ; laisse-le, car son retrait est une tâche à part. `le_havre`, `port_2000` et le monde en tuiles passent par `_charger_monde` : une marée fixe (ZH + `maree_m`) et aucun courant.
- Aucun fichier de Pytheas ne lit `plans_eau.json`.

## À faire (moteur seulement ; les données de la Seine viendront de Monde)
1. **État des lieux** : `_charger` et `_charger_monde`, `maree.py`, `champs.py`, `evaluation.py` de Monde. Dis ce que chacun apporte et ce qui manque.
2. **Contrat**, dans ton compte rendu : ce qu'un monde livre pour sa marée et son courant, en prenant le plus possible des formats existants (§ 7.7.1, `maree_harmoniques`). Je le reporterai dans `docs/`.
   - `maree/VE` et `maree/ME` de la mer, déjà définis.
   - Le long d'un cours d'eau, des nœuds sur l'axe de la partie simulée. Chaque nœud a ses amplitudes complexes VE et ME à six termes pour la hauteur, son niveau moyen propre par régime (terme de rang 0, interpolé au coefficient comme les autres ; il monte de 0,49 m de Honfleur à Caudebec) et ses amplitudes de courant le long de l'axe. Dis l'écart maximal entre nœuds que ton interpolation suppose, et pourquoi.
   - `plans_eau.json` : un polygone et son régime, marée, niveau fixe ou écluse, et les masques d'atténuation du courant (bassins, abri des digues) (document 10 § 5.8). Premier cas : le canal de Caen à la mer, à 3,40 m IGN69, sondes au zéro du port. Sans masque, le courant de la grille de 1 500 m entrerait dans les bassins du Havre et de Port 2000 : le moteur doit l'éteindre dans un masque.
3. **Moteur** :
   - **En mer** : le serveur évalue `maree/VE|ME` d'une zone du monde, avec le code d'`evaluation.py` passé dans `maree.py`. Dis ce que la grille donne aux nœuds à terre (23 928 valeurs nulles sur 3,8 millions, aucun NaN) et comment le moteur les traite au bord de l'eau.
   - Garde les méthodes d'`EnvironnementZone` que la publication appelle (`surelevation`, `courant_maree`, `maree_variable`), pour que les messages `champs` et `marees` du poste instructeur restent alimentés sans toucher au protocole.
   - **Le long d'un cours d'eau** : interpolation entre les nœuds de l'axe, amplitude et phase à part, niveau moyen compris. Le courant suit l'axe. Le raccord avec la mer est continu.
   - **Dans un plan d'eau à régime propre** : son niveau et son régime, d'après le document 10 § 5.8.
   - **Hors des données** : le comportement d'aujourd'hui. `maree_m` du scénario garde son sens (marée fixe imposée).
   - Régime ou coefficient et heure de PM sont des réglages de l'exercice, journalisés et rejoués. Donne-leur des clés dans `[environnement]` du scénario. Par défaut : VE, et la PM de Brest au début de l'exercice. La saisie au poste instructeur est l'À faire 0.30.0 ; ne la fais pas.
   - Protocole inchangé si c'est possible ; sinon, dis pourquoi au lieu de le changer.
4. **Essais sans données réelles du fleuve** :
   - Fabrique un jeu d'essai de quelques nœuds et d'un plan d'eau, dans `essais_maree\` de la copie, non versionné (les outils de test ne sont jamais publiés).
   - Montre que l'interpolation, la continuité aux nœuds, le passage mer/fleuve, le niveau tenu du plan d'eau et l'extinction du courant dans un masque tiennent.
   - Sur les grilles réelles, contrôle l'évaluateur porté : maximum du cycle au coefficient 95 face à `PM95.f32`, minimum au coefficient 120 face à `ZH.f32` (hors des nœuds de la Seine refaits par `maree_fleuve.py`), retard de PM de quelques ports face à `ports.json`. Repère : au Havre, VE, PM à 5,92 h après celle de Brest (`ports.json` : 21 290 s).
   - Monde de travail : `monde\manche` de ta copie (hors git, monde 5fd0733d1a04, copie fidèle du monde livré : n'y ajoute rien, car tout fichier entre dans l'empreinte du paquet publiée aux postes). Le paquet du monde ne livre pas encore `maree/` : le moteur lit `monde\manche\maree\` s'il existe ; à défaut, pour les essais seulement, un chemin à part vers `D:\CLAUDE_CODE\_SIMU\chantiers\3D\maree\` (lecture seule ; variable d'environnement ou option d'essai, jamais écrite dans un fichier versionné). Dis comment.
   - `zone.py` : l'orchestrateur du monde n'a rien en cours dessus (dernier changement 047ffa3) ; touche `_charger_monde` au plus petit.
5. **Non-régression** :
   - Copie `D:\CLAUDE_CODE\_SIMU\Pytheas\monde\le_havre` et `port_2000` dans `monde\` de ta copie (hors git), sans toucher aux originaux.
   - Rejoue au bit près `essai`, `le_havre` et `port_2000` avec leurs scénarios (`python -m pytheas.outils.rejouer` sur une session journalisée que tu enregistres avant ton changement).
   - Banc d'essais inchangé. Déterminisme gardé (§ 4.8).

## Fichiers et limites
- Fichiers accordés :
  - `pytheas/commun/maree.py` et `pytheas/serveur/environnement/` ;
  - `pytheas/commun/bibliotheque.py`, `pytheas/serveur/scenario/exercice.py` et `pytheas/serveur/salle.py`, pour les seules clés de marée de `[environnement]` et leur passage au fournisseur, comme `maree_m` aujourd'hui (préparation et écriture du scénario par la salle comprises) ; vérifie que `pytheas/outils/rejouer.py` les reprend sans changement, sinon dis-le. La branche `chantier/instructeur` touche aussi ces trois fichiers : changement au plus petit, à lister ligne à ligne dans le compte rendu ;
  - la ligne `essais_maree/` du `.gitignore`.
- `pytheas/commun/zone.py` : un autre orchestrateur le modifie sur `chantier/pyramide`. Garde ton changement au plus petit, et dis-le dans ton compte rendu.
- Pour tout autre fichier hors de ton périmètre, dis-le dans le compte rendu au lieu de le changer.
- Ne touche pas à `docs/`. Aucun téléchargement. Pas de lancement de la cabine ni d'essai d'ETDEL.
- N'écris que dans ta copie et le scratchpad. Lance en avant-plan, sauf ce qui dure plus de 10 min : en arrière-plan, par un script à garde `if __name__ == "__main__":`. N'arrête que tes propres processus.

## Commit
Sur `chantier/maree_monde`, une fois les contrôles passés :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Pytheas, travail en cours vers 0.29.0 — marée et courant d'un monde : » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ;
- en-tête ETDEL sur tout fichier neuf ;
- aucune donnée de monde ni outil de test dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\pytheas_maree_monde.md`, 25 lignes au plus :
- l'état des lieux ;
- le contrat proposé ;
- le moteur et les essais ;
- la non-régression ;
- ce qui manque côté Monde ;
- le commit.

Termine par les références. Réponse finale : cinq lignes.
