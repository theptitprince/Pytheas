# ETDEL © 2026 — essai de la règle de la porte mer d'un plan « ecluse » (maree_cours_eau.porte_mer)
"""python -m outils.monde_socle.maree_plans_eau_essai : plus court chemin, égalité, repli sur le fleuve, refus."""
from outils.monde_socle.maree_cours_eau import controle_zone, porte_mer
import shapely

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
E = shapely.box(0, 0, 100, 100)
dedans = {"zone": [(0, 0), (50, 0), (50, 50), (0, 50)]}
controle_zone("p", "m", dedans, E)                                                       # dans l'emprise : accepté
controle_zone("p", "m", {"zone": [(0, 0), (100.5, 0), (100.5, 1), (0, 1)]}, E)           # 0,5 m² dehors : arrondi admis
try:
    controle_zone("p", "m", {"zone": [(0, 0), (150, 0), (150, 50), (0, 50)]}, E)
    raise SystemExit("refus attendu")
except AssertionError:
    pass                                                                                 # zone dehors : refus
controle_zone("p", "m", dedans | {"prolongement": [(90, 90), (200, 90), (200, 200), (90, 200)]}, E)   # prolongement dehors : accepté
print("essai porte_mer et controle_zone : ok")
from outils.monde_socle.maree_cours_eau import portes_livrees
l = portes_livrees({"b": {"id": "b", "nom": "B", "segment": [(0.004, 1), (2, 3)], "entre": ["x", "mer"], "mats": 2},
                    "a": {"id": "a", "nom": "A", "segment": [(0, 0), (1, 1)], "entre": ["x", "y"]}})
assert [p["id"] for p in l] == ["a", "b"] and "mats" not in l[0] and l[1]["mats"] == 2 and l[1]["segment"][0] == [0.0, 1.0]
print("essai portes_livrees : ok")
