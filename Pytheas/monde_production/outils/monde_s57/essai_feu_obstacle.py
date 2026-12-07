# ETDEL © 2026 — essai du feu d'obstacle aérien d'un amer (terre.feu_obstacle, exporteur.manquants)
"""Un feu CATLIT 6 du SHOM sans couleur ni caractère sort avec COLOUR, LITCHR, SIGPER et la cote de son foyer sous le
sommet de l'amer, et passe l'exigence de l'exporteur ; au-delà de 150 m il n'est pas posé ; un autre feu est rendu tel quel.
Lancement : PYTHONPATH=. python -m outils.monde_s57.essai_feu_obstacle"""
from outils.monde_s57 import exporteur, terre

shom = {"CATLIT": "6", "LITVIS": "2"}
valeurs, note = terre.feu_obstacle(shom, 135.07)
assert valeurs["COLOUR"] == "3" and valeurs["LITCHR"] == 2 and valeurs["SIGPER"] == 3.0, valeurs
assert valeurs["HEIGHT"] == 134.07, valeurs   # foyer 1 m sous le sommet
assert terre.MARQUE in note and "arrêté du 23/04/2018" in note
assert exporteur.manquants("LIGHTS", {k: str(v) for k, v in valeurs.items()}) == []
assert exporteur.manquants("LIGHTS", shom) != []          # tel que le SHOM le donne : refusé
assert terre.feu_obstacle(shom, 240.88)[0] is None        # hors tranche : non posé
assert terre.feu_obstacle(shom | {"COLOUR": "1", "HEIGHT": 90.0}, 135.0)[0]["COLOUR"] == "1"   # la source prime
autre = {"CATLIT": "1", "COLOUR": "1"}
assert terre.feu_obstacle(autre, 50.0)[0] is autre
print("essai_feu_obstacle : conforme")
