# ETDEL © 2026 — test de octets.py sur des relevés fabriqués (python -m outils.monde_recette.test_octets)
import json, tempfile
from pathlib import Path

from outils.monde_recette.octets import au_commit, catalogue_lu, classer, git, objets_lus, poses_lues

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


def test_classes():
    E, M = "build/enc/ENC_ROOT/", "build/monde/ecdis/ENC_ROOT/"
    ap = {"build/apercus/base_hastings/a.png": "x", "build/apercus/autre/a.png": "x", "build/rapports/base_hastings_amers.md": "x",
          "build/rapports/base_wight_amers.md": "x", "build/monde/plans_eau.json": "x", "build/monde/remarquables/bati_15_1_1.glb": "x",
          "build/monde/remarquables/bati_15_2_2.glb": "x", "build/derives/ailleurs/d.gpkg": "x", "build/derives/egal/d.gpkg": "x",
          E + "XX3HASTI.000": "x", E + "XX3AUTRE.000": "x", M + "XX3AUTRE.000": "x", E + "XX3SEINE.000": "x", M + "XX3HASTI.000": "y"}
    av = {k: "a" for k in ap}
    z = ["base_hastings"]
    st = {k for _, _, k in classer(av, ap, set(), None, z, False, ["base", "base_hastings", "base_wight"], lambda *t: t == (15, 1, 1),
                                   lambda s: s == "maree/plans_eau.json", lambda k: "egal" in k, lambda s: "x")[1]}
    assert st == {"build/apercus/autre/a.png", "build/rapports/base_wight_amers.md", "build/monde/remarquables/bati_15_2_2.glb",
                  "build/derives/ailleurs/d.gpkg", E + "XX3AUTRE.000", M + "XX3AUTRE.000"}   # E+XX3HASTI : cellule du monde classée ; E+XX3SEINE : cellule du monde inchangée ; XX3AUTRE : arrêt


M = "build/monde/"


def arrets(av, ap, **k):
    return {c for _, _, c in classer(av, ap, set(), **k)[1]}


def test_copie_du_depot():
    """maree/, plans_eau.json, banque/*.glb, remarquables non bati_ : source changée au dépôt et mêmes octets."""
    ap = {M + "maree/VE.json": "x", M + "maree/ZH.f32": "x", M + "banque/balisage/a.glb": "x", M + "remarquables/eglise.glb": "x",
          M + "remarquables/bati_15_1_1.glb": "x"}
    av = {k: "a" for k in ap if "eglise" not in k}   # eglise : neuve
    changee = lambda s: s in ("maree/VE.json", "banque/balisage/a.glb", "banque/remarquables/eglise.glb", "banque/remarquables/bati_15_1_1.glb")
    assert arrets(av, ap, changee=changee, empreinte=lambda s: "x") == {M + "maree/ZH.f32", M + "remarquables/bati_15_1_1.glb"}
    assert arrets(av, ap, changee=changee, empreinte=lambda s: "y") == set(ap)   # octets autres que la source : arrêt
    assert arrets(av, ap) == set(ap)   # sans révision d'avant : arrêt
    assert not arrets({M + "maree/VE.json": "a"}, {}, changee=changee, empreinte=lambda s: None)   # source et copie ôtées


def test_catalogue():
    av, ap = {M + "banque/catalogue.json": "a"}, {M + "banque/catalogue.json": "b"}
    assert not arrets(av, ap, catalogue=lambda n: True) and arrets(av, ap, catalogue=lambda n: False) and arrets(av, ap)
    with tempfile.TemporaryDirectory() as d:   # catalogue_lu sur des fichiers, sans révision : seuls les modèles nommés
        for b, modeles in (("av", {"a": {"chemin": "balisage/a.glb"}}), ("ap", {"a": {"chemin": "balisage/a.glb", "v": 2},
                                                                              "n": {"chemin": "balisage/n.glb"}})):
            (Path(d, b) / "monde/banque").mkdir(parents=True)
            Path(d, b, "monde/banque/catalogue.json").write_text(json.dumps({"modeles": modeles}), encoding="utf-8")
        cat = catalogue_lu((Path(d, "av"), Path(d, "ap")), None)
        assert not cat({M + "banque/balisage/n.glb", M + "banque/balisage/a.glb"})   # a changé, ni neuf ni changé au dépôt
        Path(d, "ap/monde/banque/catalogue.json").write_text(json.dumps({"modeles": {"a": {"chemin": "balisage/a.glb"},
                                                                                     "n": {"chemin": "balisage/n.glb"}}}), encoding="utf-8")
        cat = catalogue_lu((Path(d, "av"), Path(d, "ap")), None)
        assert cat({M + "banque/balisage/n.glb"}) and not cat(set())   # n neuf : admis s'il est nommé


def test_balisage():
    """Objets changés tous d'une zone nommée ; modèle neuf et catalogue nommés par eux ; modèle non nommé : arrêt."""
    av = {M + "balisage.json": "a", M + "obstacles.json": "a", M + "banque/catalogue.json": "a"}
    ap = {M + "balisage.json": "b", M + "obstacles.json": "b", M + "banque/catalogue.json": "b", M + "banque/balisage/n.glb": "n",
          M + "banque/balisage/o.glb": "o"}
    nommes = lambda k: {M + "banque/balisage/n.glb"} if k.endswith("balisage.json") else set()
    assert arrets(av, ap, objets=nommes, catalogue=lambda n: bool(n)) == {M + "banque/balisage/o.glb"}
    assert arrets(av, ap, objets=nommes) == {M + "banque/balisage/o.glb", M + "banque/catalogue.json"}   # catalogue non lu
    assert arrets(av, ap, objets=lambda k: None, catalogue=lambda n: bool(n)) == set(ap)   # objet hors des zones nommées


def test_objets_lus():
    with tempfile.TemporaryDirectory() as d:
        av, ap = Path(d, "av"), Path(d, "ap")
        for b, objets in ((av, {"SAV-BOYLAT-0001": {"modele": "n", "x": 1}, "LHV-BOYLAT-0001": {"modele": "o", "x": 1}}),
                          (ap, {"SAV-BOYLAT-0001": {"modele": "n", "x": 2}, "LHV-BOYLAT-0001": {"modele": "o", "x": 1}})):
            (b / "monde/banque").mkdir(parents=True)
            (b / "monde/balisage.json").write_text(json.dumps({"objets": objets}), encoding="utf-8")
            (b / "monde/banque/catalogue.json").write_text(json.dumps({"modeles": {"n": {"chemin": "balisage/n.glb"},
                                                                                     "o": {"chemin": "balisage/o.glb"}}}), encoding="utf-8")
        assert objets_lus((av, ap), {"SAV"})(M + "balisage.json") == {M + "banque/balisage/n.glb"}
        assert objets_lus((av, ap), {"LHV"})(M + "balisage.json") is None   # SAV-… changé, zone non nommée
        assert objets_lus((av, av), {"SAV"})(M + "balisage.json") is None   # aucun objet changé : pas de cause


def test_ouvrages():
    T_ = M + "tuiles/15/"
    ap = {T_ + "1/1/ouvrages.glb": "x", T_ + "1/1/flottants.glb": "x", T_ + "2/2/flottants.glb": "x"}
    assert arrets({k: "a" for k in ap}, ap, sur_zone=lambda *t: t == (15, 1, 1)) == {T_ + "2/2/flottants.glb"}


def test_tuile_listee():
    """Tuile de 15 neuve déjà listée avant : admise si une zone nommée la recoupe, sinon arrêt."""
    ap = {**AV, T + "15/10/10/altitude.bin": "n"}
    assert not classer(AV, ap, LISTES, LISTES, sur_zone=lambda *t: t == (15, 10, 10))[1]
    assert classer(AV, ap, LISTES, LISTES, sur_zone=lambda *t: False)[1] and classer(AV, ap, LISTES, LISTES)[1]


def test_remarquable_pose():
    """Remarquable neuf, source inchangée : admis aux octets de la source et nommé par un placement neuf d'une zone nommée."""
    ap = {M + "remarquables/clocher.glb": "x"}
    k = dict(changee=lambda s: False, empreinte=lambda s: "x")
    assert not arrets({}, ap, poses=lambda c: True, **k)
    assert arrets({}, ap, poses=lambda c: False, **k) == set(ap)   # aucun placement neuf d'une zone nommée
    assert arrets({}, ap, poses=lambda c: True, changee=lambda s: False, empreinte=lambda s: "y") == set(ap)
    with tempfile.TemporaryDirectory() as d:
        av_, ap_ = Path(d, "av"), Path(d, "ap")
        for b, pl in ((av_, {}), (ap_, {"RPJ-BUISGL-1": {"fichier": "remarquables/clocher.glb"}})):
            (b / "monde/tuiles").mkdir(parents=True)
            (b / "monde/tuiles/index.json").write_text(json.dumps({"placements": pl}), encoding="utf-8")
        assert poses_lues((av_, ap_), {"RPJ"})(M + "remarquables/clocher.glb")
        assert not poses_lues((av_, ap_), {"LHV"})(M + "remarquables/clocher.glb")   # zone non nommée
        assert not poses_lues((ap_, ap_), {"RPJ"})(M + "remarquables/clocher.glb")   # placement déjà là avant


def test_revisions():
    """config/monde.toml se lit à une révision du dépôt unique (7b9c618, greffe) comme de l'ancien historique (0bd736e)."""
    assert au_commit("7b9c618", "config/monde.toml").startswith("7b9c618:./")
    assert au_commit("0bd736e", "config/monde.toml") == "0bd736e:config/monde.toml"
    assert git("rev-parse", "--verify", "--quiet", au_commit("7b9c618", "config/monde.toml")) == git(
        "rev-parse", "--verify", "--quiet", au_commit("0bd736e", "config/monde.toml"))


test_admis(); test_arret(); test_cellule(); test_sol(); test_classes(); test_copie_du_depot(); test_catalogue(); test_balisage()
test_objets_lus(); test_ouvrages(); test_tuile_listee(); test_remarquable_pose(); test_revisions(); print("ok")
