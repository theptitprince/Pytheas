# mats_hauteur
- maree_monde.py : un mât de `mats` compte 2 ou 3 nombres ([x, y] ou [x, y, z]) ; 1 ou 4+ : ErreurMaree « porte illisible (mât : [x, y] ou [x, y, z] attendu) ». Porte.mats reste (n, e), z ignoré.
- Autres lectures de `mats`/`plans_eau` côté Pytheas : aucune ne lit les mâts. zone.py publie plans_eau.json tel quel (octets, rôle plans_eau) : accepte 3 nombres. protocole.py/champs.py/monde.py n'emploient que les ids de portes (portes_fermees) ; publication.py n'existe pas. `mats` d'importer_modele.py est autre chose (fiches navire).
- Tests : tests/environnement/test_maree_portes.py (3 ajouts, zone synthétique, sans le monde réel).
