# ETDEL © 2026 — tests des feux portés par les navires : positions contre l'annexe I du RIPAM et le § 8.7
"""docs/40_navires.md § 8.7 et RIPAM (COLREG 1972), annexe I § 2 et 3.

Positions contrôlées : celles que Phileas dessine, soit les points du manifeste d'un modèle reçu, soit les positions
publiées par le serveur pour un modèle généré. x en avant du milieu de Lpp, y sur tribord, z au-dessus de la flottaison ;
L_OA centrée sur Lpp (§ 8.5) ; « au-dessus de la coque » : au-dessus de [silhouette] franc_bord.

Écart connu (xfail strict, hauteur mesurée) : feux de mouillage du Côte d'Opale (question ouverte du document 40)."""

from __future__ import annotations

from dataclasses import dataclass

import pytest

from .conftest import A_MODELE_RECU, JOUES, L_OA, cas, fiche, manifeste

GRANDS = [n for n in JOUES if L_OA(n) >= 50.0]          # deux feux de mât, deux feux de mouillage
PLUS_DE_20M = [n for n in JOUES if L_OA(n) >= 20.0]
GRANDS_RECUS = [n for n in GRANDS if n in A_MODELE_RECU]
TOLERANCE = 0.002                                       # m : positions des manifestes arrondies au millimètre


@dataclass
class Feux:
    L: float
    B: float
    coque: float                    # franc-bord, m au-dessus de la flottaison
    points: dict[str, dict]

    def z(self, nom: str) -> float:
        return float(self.points[nom]["z"])

    def x(self, nom: str) -> float:
        return float(self.points[nom]["x"])

    def haut(self, nom: str) -> float:
        """Hauteur du feu au-dessus de la coque."""
        return self.z(nom) - self.coque


@pytest.fixture
def feux(publie):
    def lire(nom: str) -> Feux:
        d = fiche(nom)
        m = manifeste(nom)
        points = m["points"]["feux"] if m else publie(nom)["feux"]
        return Feux(L_OA(nom), float(d["dimensions"]["B"]), float(d["silhouette"]["franc_bord"]), {p["nom"]: p for p in points})
    return lire


# --- § 8.7 : modèles reçus ------------------------------------------------------------------------------------------
@pytest.mark.parametrize("nom", A_MODELE_RECU)
def test_feux_de_mat_sur_les_tetes_de_mat_du_modele(nom, feux):
    """§ 8.7 : feux de mât sur les têtes de mât du modèle ([modele_3d] mats), ou sur un mât ajouté, jamais plus bas,
    quand l'annexe I les veut ailleurs."""
    f = feux(nom)
    mats = fiche(nom)["modele_3d"]["mats"]
    ajoutes = {s["feu"] for s in manifeste(nom)["points"]["supports"]}
    for feu, tete in (("mat_avant", mats[0]), ("mat_arriere", mats[-1])):
        if feu not in f.points:
            continue
        if feu in ajoutes:
            assert f.z(feu) >= tete[1]
        else:
            assert (f.x(feu), f.z(feu)) == pytest.approx(tuple(tete))


@pytest.mark.parametrize("nom", A_MODELE_RECU)
def test_supports_ajoutes(nom):
    """§ 8.7 : bras ajouté de 0,1 B au plus, mât ajouté debout sur le modèle ; rien devant les yeux hors de la passerelle
    du modèle, que le navire conduit ne montre pas."""
    d = fiche(nom)
    for s in manifeste(nom)["points"]["supports"]:
        (x, y0, z0), (_, y1, z1) = s["pied"], s["bout"]
        assert z1 >= z0 and abs(y1 - y0) <= 0.1 * d["dimensions"]["B"] + TOLERANCE
        assert s["passerelle"] or x <= d["postes_de_vue"]["x"]


@pytest.mark.parametrize("nom", GRANDS_RECUS)
def test_poteaux_des_feux_de_mouillage(nom, feux):
    """§ 8.7 : mouillage arrière au moins 1 m au-dessus du pont arrière ; mouillage avant sur un poteau."""
    f = feux(nom)
    arriere, avant = f.points["mouillage_arriere"], f.points["mouillage_avant"]
    assert arriere["z"] - arriere["sous"] >= 1.0 - TOLERANCE
    assert avant["z"] - avant["sous"] > 0.0


@pytest.mark.parametrize("nom", A_MODELE_RECU)
def test_aucun_feu_dans_la_coque(nom, feux):
    """§ 8.7 : feux posés sur un vrai pont (au moins la moitié du franc-bord), un feu pris dans le modèle est remonté."""
    f = feux(nom)
    dedans = {n: p["z"] for n, p in f.points.items() if p["z"] < 0.5 * f.coque}
    assert not dedans


# --- Annexe I § 2 : positions verticales ----------------------------------------------------------------------------
@pytest.mark.parametrize("nom", JOUES)
def test_hauteur_du_feu_de_mat_avant(nom, feux):
    """Annexe I 2 a i : 20 m et plus, au moins 6 m au-dessus de la coque, ou la largeur si elle passe 6 m, sans devoir
    passer 12 m ; 2 a iii : de 12 à 20 m, au moins 2,5 m au-dessus du plat-bord."""
    f = feux(nom)
    exige = max(6.0, min(f.B, 12.0)) if f.L >= 20.0 else 2.5
    assert f.haut("mat_avant") >= exige - TOLERANCE


@pytest.mark.parametrize("nom", GRANDS)
def test_feu_de_mat_arriere_plus_haut(nom, feux):
    """Annexe I 2 a ii : feu de mât arrière au moins 4,5 m plus haut que l'avant."""
    f = feux(nom)
    assert f.z("mat_arriere") - f.z("mat_avant") >= 4.5 - TOLERANCE


@pytest.mark.parametrize("nom", JOUES)
def test_feux_de_cote_sous_les_trois_quarts(nom, feux):
    """Annexe I 2 g : feux de côté aux trois quarts au plus de la hauteur du feu de mât avant au-dessus de la coque."""
    f = feux(nom)
    for cote in ("cote_babord", "cote_tribord"):
        assert f.haut(cote) <= 0.75 * f.haut("mat_avant") + TOLERANCE


@pytest.mark.parametrize("nom", JOUES)
def test_colonne_de_signalisation_ecarts(nom, feux):
    """Annexe I 2 i et § 8.7 : colonne de haut en bas rouge 1, blanc 2, rouge 3 (rouge 4), à 2 m d'écart (1 m sous
    50 m, ESTIME du § 8.7), sur une même verticale."""
    f = feux(nom)
    colonne = [n for n in ("rouge_1", "blanc_2", "rouge_3", "rouge_4") if n in f.points]
    assert len(colonne) == (4 if f.L >= 50.0 else 3)
    ecart = 2.0 if f.L >= 50.0 else 1.0
    for haut, bas in zip(colonne, colonne[1:]):
        assert f.z(haut) - f.z(bas) == pytest.approx(ecart, abs=TOLERANCE)
        assert (f.x(haut), f.points[haut]["y"]) == pytest.approx((f.x(bas), f.points[bas]["y"]))


@pytest.mark.parametrize("nom", JOUES)
def test_colonne_de_signalisation_hauteur(nom, feux):
    """Annexe I 2 i ii : le feu le plus bas à 4 m au moins au-dessus de la coque (20 m et plus) ; 2 i iii : 2 m au
    moins au-dessus du plat-bord sous 20 m."""
    f = feux(nom)
    bas = "rouge_4" if "rouge_4" in f.points else "rouge_3"
    assert f.haut(bas) >= (4.0 if f.L >= 20.0 else 2.0) - TOLERANCE


@pytest.mark.parametrize("nom", GRANDS)
def test_feu_de_mouillage_avant_six_metres(nom, feux):
    """Annexe I 2 k : navire de 50 m et plus, feu de mouillage avant à 6 m au moins au-dessus de la coque."""
    assert feux(nom).haut("mouillage_avant") >= 6.0 - TOLERANCE


@pytest.mark.parametrize("nom", cas(GRANDS, {
    "ferry_cote_d_opale": "annexe I 2 k : mouillage arrière (16,66 m) plus haut que l'avant (15,50 m) ; admis par défaut, "
                          "question ouverte 3 du document 40"}))
def test_feu_de_mouillage_arriere_plus_bas(nom, feux):
    """Annexe I 2 k : feu de mouillage avant au moins 4,5 m plus haut que l'arrière."""
    f = feux(nom)
    assert f.z("mouillage_avant") - f.z("mouillage_arriere") >= 4.5 - TOLERANCE


# --- Annexe I § 3 : positions horizontales --------------------------------------------------------------------------
@pytest.mark.parametrize("nom", GRANDS)
def test_distance_entre_les_feux_de_mat(nom, feux):
    """Annexe I 3 a : distance horizontale entre les feux de mât au moins égale à la moitié de la longueur, sans devoir
    passer 100 m."""
    f = feux(nom)
    assert f.x("mat_avant") - f.x("mat_arriere") >= min(0.5 * f.L, 100.0) - TOLERANCE


@pytest.mark.parametrize("nom", GRANDS)
def test_feu_de_mat_avant_dans_le_quart_avant(nom, feux):
    """Annexe I 3 a : feu de mât avant à un quart de la longueur au plus de l'étrave."""
    f = feux(nom)
    assert 0.0 < 0.5 * f.L - f.x("mat_avant") <= 0.25 * f.L + TOLERANCE


@pytest.mark.parametrize("nom", PLUS_DE_20M)
def test_feux_de_cote_pas_en_avant_du_feu_de_mat(nom, feux):
    """Annexe I 3 b : 20 m et plus, feux de côté pas en avant du feu de mât avant."""
    f = feux(nom)
    for cote in ("cote_babord", "cote_tribord"):
        assert f.x(cote) <= f.x("mat_avant") + TOLERANCE


@pytest.mark.parametrize("nom", A_MODELE_RECU)
def test_feux_de_cote_au_borde(nom, feux):
    """Annexe I 3 b et § 8.7 : feux de côté au bordé ou près de lui, à 1 m au plus (ESTIME) en dedans de la demi-largeur
    du modèle à leur abscisse."""
    f = feux(nom)
    for cote in ("cote_babord", "cote_tribord"):
        assert f.points[cote]["borde"] - abs(f.points[cote]["y"]) <= 1.0 + TOLERANCE


@pytest.mark.parametrize("nom", JOUES)
def test_feux_de_cote_babord_et_tribord(nom, feux):
    """Règle 21 b et § 4.7 : feu rouge à bâbord (y < 0), vert à tribord (y > 0), à la même abscisse et à la même hauteur."""
    f = feux(nom)
    babord, tribord = f.points["cote_babord"], f.points["cote_tribord"]
    assert babord["y"] < 0.0 < tribord["y"]
    assert (babord["x"], babord["z"]) == pytest.approx((tribord["x"], tribord["z"]))
