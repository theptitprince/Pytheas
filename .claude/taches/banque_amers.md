<!-- ETDEL © 2026 — tâche banque_amers (agent monde_3d) -->
# Banque : pylône en treillis, clocher de Quillebeuf, bouée-tonneau (question 79)

Lis d'abord le cadre : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_cadre_30_11.md`. Ta copie : `chantiers\banque_amers`, branche `chantier/banque_amers`.

## À faire
1. **Pylône électrique en treillis**, pour le pylône de Radicatel (RPJ-LNDMRK-0003, zone seine_aval, environ 130 m ESTIME par l'ombre) :
   - 4 pieds et 4 faces ajourées, avec membrures et croix de Saint-André, sans isolateurs ;
   - sur le modèle du treillis de la torchère (`outils/monde_3d/banque_remarquables_seine.py`, `seine_treillis`, `TREILLIS`), sans recopier ce qui se réemploie ;
   - hauteur et empattement sourcés (type de pylône RTE de traversée de la Seine), ou ESTIME avec méthode.
2. **Clocher de Quillebeuf** : regarde dans `.claude\taches\journal\` le relevé de Seine aval sur Quillebeuf (« défauts des vues ») pour savoir ce qui manque. Fais le modèle à la banque, d'après les sources ouvertes (Mérimée, IGN BD TOPO, LiDAR HD de seine_aval, déjà téléchargé). Google Earth sert à regarder seulement ; ses captures se rangent dans `captures\<sujet>\google_earth\`.
3. **Bouée-tonneau** (question 79 de `docs/30_monde.md`, lis-la) : le modèle de la banque balisage, comme les autres bouées (`outils/monde_3d/banque_balisage*.py`).
4. Pour chaque modèle : la ligne du catalogue, sa source et sa licence, une planche de rendu dans `captures\monde_tuiles\banque_*.png`, et le nombre de triangles.
5. Ne pose aucun modèle dans un maître ni dans une fiche : seine_aval n'est pas dans ta copie. Dis seulement la clé de fiche qui l'emploierait.
Blender est dans `D:\CLAUDE_CODE\_SIMU\outils\`. Un rendu à la fois.
