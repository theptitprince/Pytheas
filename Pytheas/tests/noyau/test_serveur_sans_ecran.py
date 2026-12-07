# ETDEL © 2026 — tests du noyau : serveur sans écran, aucune bibliothèque graphique chargée (règle 3, § 2)
"""Principe 3 : le cœur de `pytheas/serveur/` et `pytheas/commun/` n'importe aucune bibliothèque graphique ; la
supervision (Tkinter) est un client dans un processus séparé."""

from __future__ import annotations

import json

GRAPHIQUES = ("tkinter", "_tkinter", "turtle", "matplotlib", "PIL", "pygame", "pyglet", "PyQt5", "PyQt6", "PySide2",
              "PySide6", "wx", "kivy", "OpenGL", "glfw", "vtk", "cv2")

# Importe ce qu'on lui nomme, puis écrit les bibliothèques graphiques présentes dans sys.modules.
CODE = """
import importlib, json, pkgutil, sys
import pytheas.serveur
if {tout}:
    import pytheas.commun
    for paquet in (pytheas.serveur, pytheas.commun):
        for module in pkgutil.walk_packages(paquet.__path__, paquet.__name__ + "."):
            if ".supervision" not in module.name and not module.name.endswith("__main__"):
                importlib.import_module(module.name)
import pytheas.serveur.__main__
charges = sorted(nom for nom in sys.modules if nom.split(".")[0] in {graphiques!r})
print(json.dumps({{"graphiques": charges, "modules": sum(nom.startswith("pytheas.") for nom in sys.modules)}}))
"""


def test_import_du_serveur_sans_bibliotheque_graphique(python_neuf):
    """Après `import pytheas.serveur` et le point d'entrée du serveur, dans un processus neuf."""
    lu = json.loads(python_neuf("-c", CODE.format(tout=False, graphiques=GRAPHIQUES)))
    assert lu["graphiques"] == []


def test_tout_le_coeur_sans_bibliotheque_graphique(python_neuf):
    """Après l'import de tous les modules de `pytheas.serveur` (hors supervision) et de `pytheas.commun`."""
    lu = json.loads(python_neuf("-c", CODE.format(tout=True, graphiques=GRAPHIQUES)))
    assert lu["modules"] > 30                # garde : le parcours a bien importé le cœur
    assert lu["graphiques"] == []
