# ETDEL © 2026 — essai de la règle de la porte mer d'un plan « ecluse » (maree_cours_eau.porte_mer)
"""python -m outils.monde_socle.maree_plans_eau_essai : plus court chemin, égalité, repli sur le fleuve, refus."""
from outils.monde_socle.maree_cours_eau import porte_mer

# A -p1- B -p2- C ; p3 : C-mer ; p4 : A-mer (fleuve) ; p5 : B-D ; p6 : D-mer
G = {"p1": ["A", "B"], "p2": ["B", "C"], "p3": ["C", "mer"], "p4": ["A", "mer"], "p5": ["B", "D"], "p6": ["D", "mer"]}
assert porte_mer("C", G, set()) == "p3"                    # sa propre porte mer
assert porte_mer("A", G, {"p4"}) == "p3"                   # p3 et p6 à 3 portes ; plus petit identifiant ; p4 fleuve écartée
assert porte_mer("A", G, set()) == "p4"                    # sur la mer, la plus proche l'emporte
assert porte_mer("B", G, set()) == "p3"                    # égalité à 2 portes (p3, p6) : plus petit identifiant
assert porte_mer("A", {"p1": ["A", "B"], "p4": ["B", "mer"]}, {"p4"}) == "p4"   # repli : seul le fleuve
try:
    porte_mer("A", {"p1": ["A", "B"]}, set())
    raise SystemExit("refus attendu")
except ValueError:
    pass
print("essai porte_mer : ok")
