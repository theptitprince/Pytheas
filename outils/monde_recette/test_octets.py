# ETDEL © 2026 — test de octets.py sur des relevés fabriqués (python -m outils.monde_recette.test_octets)
from outils.monde_recette.octets import classer

T = "build/monde/tuiles/"
LISTES = {(15, 10, 10)}
AV = {T + "15/11/10/terrain.glb": "a", T + "15/50/50/fonds_25.bin": "b", "build/monde/monde.json": "c"}


def test_admis():
    ap = {**AV, T + "15/10/10/altitude.bin": "n", T + "15/11/10/terrain.glb": "z", "build/monde/monde.json": "d"}
    assert not classer(AV, ap, LISTES)[1]   # tuile neuve, couture de la voisine, fichier global


def test_arret():
    ap = {**AV, T + "15/10/10/altitude.bin": "n", T + "15/50/50/fonds_25.bin": "x"}   # tuile non voisine changée
    assert classer(AV, ap, LISTES)[1] == [("change", None, T + "15/50/50/fonds_25.bin")]
    assert classer(AV, {**AV, T + "15/9/9/altitude.bin": "n"}, LISTES)[1]   # tuile neuve hors de la liste


def test_cellule():
    E = "build/monde/ecdis/ENC_ROOT/"
    av = {E + "XX3HASTI.000": "a", E + "XX3SEINE.000": "b"}
    assert not classer({}, {E + "XX3HASTI.000": "n"}, set(), None, ["base_hastings"])[1]
    assert classer(av, {**av, E + "XX3SEINE.000": "x"}, set(), None, ["base_hastings"])[1]   # autre cellule : arrêt


def test_sol():
    a, g = T + "15/50/50/altitude.bin", T + "15/50/50/terrain.glb"
    av = {a: "a", g: "g"}
    assert not classer(av, {a: "a", g: "x"}, LISTES, None, (), True)[1] and classer(av, {a: "a", g: "x"}, LISTES)[1]
    assert not classer(av, {a: "a"}, LISTES, None, (), True)[1]   # terrain.glb disparu
    assert classer(av, {a: "b", g: "x"}, LISTES, None, (), True)[1]   # altitude.bin change aussi : arrêt


test_admis(); test_arret(); test_cellule(); test_sol(); print("ok")
