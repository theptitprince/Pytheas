# Journal : journaux_monde
Commit sur chantier/journaux_monde (pytheas/serveur/journaux.py). Test : chantiers\journaux_monde\tests\serveur\test_journaux_monde.py (non suivi).
- edition_zone : repli sur paquet.json (version, éditions des cellules) si empreinte.toml absent ; ancien format inchangé. Lu sur le monde manche : f31e776bc272, 40 cellules.
- PERIODE_EXAMEN 0,2 -> 0,1 s (période des états publiés) : toute alerte de 0,1 s ou plus tombe sur un examen. Coût : message_etat deux fois plus souvent dans le thread d'écriture (non mesuré).
- Annonce de la version au départ : impossible sans toucher __main__.py (la ligne de départ et serveur.log ne portent que version Pytheas, scénario, zone) ; non fait.
- Déterminisme : l'examen ne fait que lire l'instantané (déjà copié) dans le thread d'écriture ; aucun état physique ni générateur touché, rejeu inchangé (tests de rejeu/journaux : 25 passés).
- Ajout : __main__.py annonce « Monde « zone » : version <empreinte_paquet> » après la ligne de départ (si non vide). Essai zone essai, ports 47997/98, 3 s : OK.
