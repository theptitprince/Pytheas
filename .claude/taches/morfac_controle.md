<!-- ETDEL © 2026 — tâche morfac_controle (agent monde_3d), le 02/12/2026 avant la recette de E -->
# Contrôle des MORFAC : règle décidée par le CATMOR, et essai du rayon

Travaille dans `chantiers\fusion_seine`, qui porte le correctif provisoire 0edd5bd dans `outils/monde_3d/monde.py`, `controler_ouvrages`. Ne lance pas `monde` en entier.

## Décision (orchestrateur général, 01/12/2026)
La règle de comparaison se décide par le CATMOR, jamais par le résultat. Un repli « au centre quand le millimètre échoue » est exclu, parce qu'il avalerait n'importe quel défaut.
- **CATMOR dont le lot morfac n'a pas changé le rayon** (1 et 2, ducs-d'Albe, 1,5 m) : comparaison au millimètre, sommet à sommet, comme les autres ouvrages.
- **CATMOR dont le lot a changé le rayon** (3, 5, autres, et le coffre 7) : comparaison au centre, à 1 cm. Leur rayon est tenu par l'essai ci-dessous.
- Le CATMOR se lit dans le maître (`S["objets"]` ou la source qu'emploie `generer.py`), pas dans le nom.

## À faire
1. Dans `controler_ouvrages`, la règle par CATMOR.
2. Un **essai du rayon** dans l'essai du générateur, ou un essai court sur les tuiles écrites :
   - pour chaque MORFAC, le rayon mesuré égale `RAYONS_CATMOR` de son CATMOR (`generer.py`) ;
   - le coffre CATMOR 7 est dans `flottants.glb` et dans aucun `ouvrages.glb`.
3. Rejoue les deux contrôles sur les tuiles déjà écrites dans `build/monde`, et donne les comptes par CATMOR.
4. Commit avec l'identité du cadre ; aucune mention d'outil.
