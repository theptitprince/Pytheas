# ETDEL © 2026 — tests : fonds du monde en pyramide de tuiles z/x/y (BathymetrieNiveaux), sur un petit monde synthétique
"""docs/30_monde.md § 7.5.1 et § 7.12.1 (grilles par tuile, la plus fine présente l'emporte), contrat de la pyramide
(point 3). Monde synthétique écrit dans un dossier temporaire : un niveau 13 (pas de 10 m) et, dedans, une tuile de
niveau 15 (pas de 5 m), des NaN au bord de chacune ; valeurs attendues écrites à la main."""

from __future__ import annotations

import json

import numpy as np
import pytest

from pytheas.commun.bathymetrie import BathymetrieGrille, BathymetrieNiveaux

ZH, PM95 = -4.0, 3.0                  # m au-dessus du niveau moyen
HORS_MONDE = 50.0                     # m, ZH : cote rendue hors de toute grille (valeur d'essai)
EMPRISE = dict(n_min=0.0, n_max=40.0, e_min=0.0, e_max=40.0, pas_grille_message=10.0, isobathes=())


def ecrire_tuile(racine, z, x, y, x0, y0, pas, altitudes, nom="altitude"):
    dossier = racine / str(z) / str(x) / str(y)
    dossier.mkdir(parents=True, exist_ok=True)
    altitudes = np.asarray(altitudes, dtype="<f4")
    altitudes.tofile(dossier / f"{nom}.bin")
    (dossier / f"{nom}.json").write_text(json.dumps({
        "format": 1, "fichier": f"{nom}.bin", "type": "float32", "boutisme": "petit",
        "colonnes": altitudes.shape[1], "lignes": altitudes.shape[0], "pas_m": pas, "origine": {"x": x0, "y": y0},
        "calage": "centre_de_maille", "ordre_lignes": "sud_vers_nord", "unite": "m", "reference": "niveau moyen"}),
        encoding="utf-8")


# Niveau 13 : 4 × 4 mailles de 10 m depuis (0, 0), altitude −10 (cote 6), ligne nord (centres à n = 35) en NaN.
GROSSIER = np.full((4, 4), -10.0)
GROSSIER[3, :] = np.nan
# Niveau 15 : 4 × 4 mailles de 5 m depuis (10, 10), altitude −(20 + 2·colonne) (cotes 16, 18, 20), colonne est en NaN.
FIN = np.tile(-(20.0 + 2.0 * np.arange(4)), (4, 1))
FIN[:, 3] = np.nan


@pytest.fixture
def tuiles(tmp_path):
    ecrire_tuile(tmp_path, 13, 1, 1, 0, 0, 10.0, GROSSIER)
    ecrire_tuile(tmp_path, 15, 4, 4, 10, 10, 5.0, FIN)
    return tmp_path


def fonds(tuiles, cote_terre=None):
    return BathymetrieNiveaux.depuis_tuiles(sorted(tuiles.glob("*/*/*/*.json")), ZH, HORS_MONDE, cote_terre=cote_terre,
                                            **EMPRISE)


def test_la_plus_fine_presente_l_emporte(tuiles):
    b = fonds(tuiles)
    # (n, e) : fin (quatre nœuds), fin, grossier (nœud est du fin en NaN), grossier (hors du fin),
    # hors du monde (ligne nord du grossier en NaN), hors du monde (loin)
    n = np.array([15.0, 20.0, 20.0, 5.0, 33.0, -100.0])
    e = np.array([15.0, 20.0, 24.0, 5.0, 5.0, -100.0])
    attendu = np.array([17.0, 19.0, 6.0, 6.0, HORS_MONDE, HORS_MONDE])
    assert np.array_equal(b.cotes(n, e), attendu)
    assert np.array_equal(b.cotes_carte(n, e), attendu)
    assert [b.present(a, c) for a, c in zip(n, e)] == [True, True, True, True, False, False]
    assert b.cote(15.0, 15.0) == 17.0
    assert b.pas == 5.0 and b.fond == 20.0 and b.cote_min == 6.0 and b.chenaux == ()


def test_diffusion_des_formes(tuiles):
    """Grille (colonne × ligne), comme la lit le radar : même résultat que point par point."""
    b = fonds(tuiles)
    n, e = np.array([5.0, 15.0, 33.0]), np.array([5.0, 15.0, 20.0, 24.0])
    grille = b.cotes(n[:, None], e[None, :])
    assert grille.shape == (3, 4)
    N, E = np.meshgrid(n, e, indexing="ij")
    assert np.array_equal(grille, b.cotes(N.ravel(), E.ravel()).reshape(3, 4))


def test_relecture_memes_octets_et_deux_appels_au_bit(tuiles):
    b, c = fonds(tuiles), fonds(tuiles)
    fin, grossier = b.niveaux
    assert (fin.z, grossier.z) == (15, 13)
    attendu_fin = (np.float32(ZH) - FIN.astype(np.float32))
    assert fin.grille.dense().tobytes() == attendu_fin.tobytes()          # NaN compris, même place
    assert [m.grille.dense().tobytes() for m in b.niveaux] == [m.grille.dense().tobytes() for m in c.niveaux]
    rng = np.random.default_rng(20261117)
    n, e = rng.uniform(-5.0, 45.0, 2000), rng.uniform(-5.0, 45.0, 2000)
    assert b.cotes(n, e).tobytes() == b.cotes(n, e).tobytes() == c.cotes(n, e).tobytes()
    assert b.message() == c.message()


def test_meme_interpolation_que_bathymetrie_grille(tmp_path):
    """Pied des ouvrages compris : une grille seule, sans NaN, donne au bit près les cotes de `BathymetrieGrille`."""
    altitudes = np.array([[-10.0, -9.0, 5.0, 6.0], [-11.0, -8.0, 4.0, 7.0], [-12.0, -7.5, -1.0, 8.0]])
    ecrire_tuile(tmp_path, 13, 1, 1, 0, 0, 10.0, altitudes)
    cote_terre = ZH - PM95
    b = fonds(tmp_path, cote_terre)
    g = BathymetrieGrille.depuis_monde(altitudes, 0.0, 0.0, 10.0, ZH, **EMPRISE, cote_terre=cote_terre)
    rng = np.random.default_rng(1)
    n, e = rng.uniform(5.0, 25.0, 5000), rng.uniform(5.0, 35.0, 5000)
    assert b.cotes(n, e).tobytes() == g.cotes(n, e).tobytes()
    assert b.cotes_carte(n, e).tobytes() == g.cotes_carte(n, e).tobytes()


def test_fonds_25_pour_le_moteur_seulement(tuiles):
    """§ 7.12.1, fonds de la base à 25 m (tuile de 9) : un niveau entre le 13 et le 11, lu par le moteur, jamais par
    la carte ; le niveau le plus grossier reste celui de 200 m (cote hors du monde)."""
    ecrire_tuile(tuiles, 9, 0, 0, 0, 0, 200.0, np.full((2, 2), -10.0))                    # nœuds 100 et 300 : cote 6
    ecrire_tuile(tuiles, 9, 0, 0, 0, 0, 25.0, np.full((16, 16), -30.0), "fonds_25")       # nœuds 12,5 à 387,5 : 26
    b = fonds(tuiles)
    assert [m.pas for m in b.niveaux] == [5.0, 10.0, 25.0, 200.0] and b.niveaux[-1].z == 9
    n = np.array([15.0, 200.0, 350.0])        # au 15 ; hors du 13 : 25 m au moteur, 200 m à la carte ; 25 m seul
    assert np.array_equal(b.cotes(n, n), [17.0, 26.0, 26.0])
    assert np.array_equal(b.cotes_carte(n, n), [17.0, 6.0, HORS_MONDE])
    assert b.present(350.0, 350.0) and not b.present(395.0, 395.0)


def test_maille_donnee_deux_fois_refusee(tuiles):
    ecrire_tuile(tuiles, 15, 4, 5, 10, 10, 5.0, FIN)
    with pytest.raises(ValueError, match="déjà donnée"):
        fonds(tuiles)


def test_blocs_egaux_a_la_mosaique_pleine(tmp_path):
    """Mosaïque par blocs (TAILLE_BLOC) : deux tuiles à cheval sur plusieurs blocs, dont un partagé, NaN au hasard ;
    la mosaïque pleine qu'elle rend est celle assemblée à la main, au bit près, et les blocs tout NaN ne sont pas
    gardés."""
    from pytheas.commun.bathymetrie import TAILLE_BLOC
    rng = np.random.default_rng(7)
    a, b = rng.uniform(-30.0, 5.0, (150, 200)), rng.uniform(-30.0, 5.0, (150, 130))
    a[rng.random(a.shape) < 0.2] = np.nan
    b[:, :] = np.nan
    b[:40, :60] = -12.0                         # le reste de la tuile est hors de ses mailles
    ecrire_tuile(tmp_path, 15, 0, 0, 0, 0, 5.0, a)
    ecrire_tuile(tmp_path, 15, 1, 0, 1000, 0, 5.0, b)              # colonnes 200 à 329
    m = fonds(tmp_path).niveaux[0]
    attendu = np.full((150, 330), np.nan, dtype=np.float32)
    attendu[:, :200] = np.float32(ZH) - a.astype(np.float32)
    attendu[:, 200:] = np.float32(ZH) - b.astype(np.float32)
    assert m.grille.shape == (150, 330) and m.grille.dense().tobytes() == attendu.tobytes()
    occupes = {(i // TAILLE_BLOC, j // TAILLE_BLOC) for i, j in zip(*np.nonzero(~np.isnan(attendu)))}
    assert len(m.grille.blocs) == 1 + len(occupes)                 # rang 0 : bloc vide
