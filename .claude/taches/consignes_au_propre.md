Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans le rapport. Tâche : mettre les consignes au propre après les décisions d'ETDEL du 16/11/2026 sur le système du monde, et retirer ce qui est devenu caduc. Aucun code : seulement les documents de `D:\CLAUDE_CODE\_SIMU\docs\`. Lis d'abord `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, `docs/90_organisation.md` § 14.2 (règles des consignes), puis **en entier** `docs/30_monde.md`.

## Règles des consignes (§ 14.2, à tenir à la lettre)
- Seulement les décisions en vigueur ; aucun historique (il est dans `CHANGELOG.md` et git) ; un travail fait sort de l'« À faire », une question réglée sort des « Questions ouvertes ».
- La numérotation des § n'est jamais refaite (le code y renvoie) : un § vidé garde son numéro et dit en une ligne où est passé son sujet ; un sujet nouveau prend le prochain numéro libre de son domaine.
- Un sujet vit dans un seul document ; les autres y renvoient par son §.
- Chaque document se termine par sa liste de références (documents utilisés, puis documents utiles).
- Rien n'est inventé : une valeur sans source reste marquée `ESTIME`, ou « à confirmer ».

## Décisions d'ETDEL du 16/11/2026 (elles font foi ; le § 7.5 de `docs/30_monde.md`, déjà réécrit, en est le texte de référence : ne le contredis pas, complète-le seulement si un détail manque)
1. **Pyramide de tuiles** : carroyage `z/x/y` des cartes en ligne ; cinq niveaux de détail 9, 11, 13, 15 et 16 (tableau du § 7.5.1) ; les tuiles 3D et les fonds livrés suivent ce carroyage ; le plan de calcul reste le Lambert Manche.
2. **Un seul monde** : chaque tuile une fois ; la tuile la plus fine présente à un point l'emporte, pour la 3D comme pour les fonds, dans le moteur aussi. Le chargement de plusieurs zones recollées par le moteur est abandonné.
3. **Zone fine = liste de tuiles** (niveaux mêlés) ; elle remplace le rectangle calé sur la grille de 1 km et le contour de patch comme limite de production. Règles : le port entier est dedans ; jamais plus d'un niveau de détail d'écart entre tuiles voisines (l'anneau remplace la bande de raccord de 100 à 200 m) ; fin ne veut pas dire tout modelé.
4. **Base** : niveau 11 le long des côtes, 9 au large, par lots d'une tuile de niveau 9 ; relief, trait de côte, fonds, grands amers, balisage flottant ; **ni villages ni bâti générique**. Elle remplace la « fenêtre de la baie de Seine » et le pavage en fenêtres A à F de la préparation d'extension.
5. **Embouchure de la Seine** = une seule zone : Le Havre complet et ses chenaux, Port 2000, Honfleur, la Seine jusqu'à Port-Jérôme (« Le Havre et Port 2000, c'est le même port »). Un chenal dragué en pleine eau se tient au niveau 13.
6. **Par bassin** : un bassin navigué en commerce par des navires de 50 m se modèle en entier ; tout autre bassin est du décor flottant qui suit la marée ; barrière invisible à l'entrée ; classement sans question à ETDEL, vu au gel 1.
7. **Maîtres** : toujours l'unité de travail et de validation ; étapes 1 à 7 de la recette inchangées ; les étapes 8 à 12 produisent les tuiles de la pyramide, l'index et le paquet du monde.
8. **Cartes S-57** : une cellule par bande et par zone, limites sur des bords de tuiles. Affichage de l'ECDIS et de la carte du poste instructeur en Mercator directe (document 50).
9. **Sources inchangées** : OSM pour le trait de côte et la terre, le SHOM d'abord pour les fonds, le balisage et les amers.
10. **Modèle de Terre** : le plan (Lambert Manche) ; la sphère est pour plus tard.
11. Règle de procédé du 15/11/2026 : on committe quand ETDEL valide (§ 14.6, déjà écrit).

## État réel à dire tel quel (ne pas l'enjoliver)
- Dans `main` et au dossier d'essai : zones `le_havre` (édition 3) et `port_2000` (édition 3), **encore au découpage d'avant** (tuiles de 1 km en Lambert, un monde par zone, une zone par exercice) ; elles restent jouables ainsi jusqu'à leur régénération en pyramide.
- Moteur et postes : Lambert Manche seul ; carte S-57 et radar sur une zone du monde ; fond vertical au pied des ouvrages et faces de quai ; radar à la demande ; ECDIS.
- Chez Monde, non committé et non validé : Antifer (étape 6, six points du gel 3 à trancher par ETDEL), Seine estuaire (étape 4) ; l'état de reprise de chacun est à la fin de `.claude/taches/journal/monde_antifer.md` et `monde_seine.md` (à lire pour l'« À faire »).

## Travail
1. **`docs/30_monde.md`** : mettre en accord avec les décisions les § qui décrivent encore l'ancien découpage (au moins 7.3.6, 7.6, 7.8, 7.10, 7.11, 7.12.1, 7.13, 7.15 glossaire, 7.16) ; nettoyer l'« À faire » (retirer le fait : étapes closes du Havre et de Port 2000, socle fusionné, carte et radar sur un monde… ; garder ce qui reste à faire, rangé dans l'ordre de reprise déjà écrit) et les « Questions ouvertes » (retirer les réglées, corriger celles que la pyramide change). Quand une puce mêle une décision d'ETDEL encore en vigueur et un état d'avancement périmé, garde la décision, en une phrase, à sa place dans la procédure, et retire l'état. Dans le doute, garde, et liste le passage dans le rapport.
2. **Autres documents** : cherche ce que ces décisions rendent caduc dans `docs/00_cadre.md`, `10_physique.md`, `20_instruments.md`, `50_postes.md`, `90_organisation.md` (feuille de route § 15, chantiers § 14.3, « Questions ouvertes ») et corrige ce qui est sans ambiguïté (par exemple : grille radar « par tuile », chargement de la vue 3D, cartes de l'ECDIS, lignes 0.28.0 à 0.32.0 de la feuille de route). Ne touche à rien d'autre dans ces documents. `docs/40_navires.md` n'est pas concerné.
3. Ne modifie pas `CLAUDE.md` : dis seulement dans le rapport ce qui y serait à corriger.
4. Garde le style des documents (phrases courtes, puces, tableaux), leurs fins de ligne et leur encodage UTF-8.

## Vérifications
- Recherche des termes de l'ancien découpage dans `docs\` après ton passage (« bande de raccord », « fenêtre de la baie de Seine », « 1 km », « 2, 4 et 8 km », « rectangle », « contour du patch », « bâti générique », « U2 », « U3 », « patch ») : chaque occurrence restante est justifiée dans le rapport (état réel d'aujourd'hui, ou sens encore valable).
- Tous les renvois « § x.y » des passages que tu as touchés pointent sur un § qui existe et qui traite bien du sujet.
- Aucun § n'a changé de numéro ; chaque document a toujours ses « Questions ouvertes » et ses « Références ».
- Une sauvegarde des documents d'avant existe hors des dépôts (`C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\e2e7763c-28dd-4a3e-ab58-77b6f17ef060\scratchpad\consignes_avant_2026-11-16\`) : sers-t'en pour comparer, ne la modifie pas.

## Interdits
Aucun code, aucun dépôt (`Pytheas`, `Phileas`, `Monde`, `chantiers\`), ni `_SIMU_ESSAI`, ni `.claude\agents\`, ni `CLAUDE.md`. Aucun fichier nouveau dans `docs\`. Aucun téléchargement.

## Rapport
Court, dans `.claude/taches/journal/consignes_au_propre.md`, rendu aussi en réponse : par document, ce qui a été retiré, réécrit ou gardé dans le doute ; les questions ouvertes retirées et celles qui restent ; les occurrences restantes des anciens termes et pourquoi ; ce qui serait à corriger dans `CLAUDE.md` ; ce qui te paraît contradictoire ou manquant dans les décisions elles-mêmes. Termine par la liste des références.
