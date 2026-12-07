# ETDEL © 2026 — étude du raccord : une production (dérivés de bande 3 + XX3SEINE édition 2) hors du dépôt
#   produire.py R3[hc]moy | R3[hc]max | R3[hc]monde (hc : hors des contours des maîtres ; R3hcmonde2 : hors contours jugé au centre de la maille de 25 m)
import sys

from r3lib import *

nom = sys.argv[1]
if True:
    hc = "maille" if nom == "R3hcmonde2" else nom.startswith("R3hc")
    regle = "monde" if nom == "R3hcmonde2" else nom[4:] if hc else nom[2:]
    mnt = composite(S["f5"], regle, mosaiques_livrees() if regle == "monde" else None, hc=hc)
r = produire(nom, mnt)
print({k: v for k, v in r.items() if k != "journal"})
print(r["journal"])
