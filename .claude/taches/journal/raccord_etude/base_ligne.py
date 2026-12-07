# ETDEL © 2026 — étude du raccord : constat refait sur le monde 2dfed40bc54f (contrôle des lectures, écarts carte ≤ fond)
from commun import *

livre = mosaiques_livrees()
refait = assembler(S)
for z in (15, 13, 11, 9):
    a, b = livre[z][2], refait[z][2]
    assert livre[z][:2] == refait[z][:2] and a.shape == b.shape and np.array_equal(a, b, equal_nan=True), z
print("grilles 15, 13, 11, 9 recalculées = build/monde au bit près ; niveaux livrés :", sorted(livre))
verifier_moteur(livre)
print("lecture moteur = BathymetrieNiveaux.cotes (chantier pyramide) sur 20 000 points")
alt_r, niv_r = R.altitude_monde(BUILD / "monde", X, Y)
alt_m, niv_m = lire_maille(livre, X, Y)
assert np.array_equal(alt_r, alt_m, equal_nan=True), "lecture à la maille ≠ recette"
print("lecture à la maille = recette.altitude_monde")
jeux = [preparer_jeu(jeu_derives()), preparer_jeu(jeu_cellule())]
for lecture in ("maille", "moteur"):
    alt, niv = lire(livre, lecture)
    for j in jeux:
        print(f"{lecture}/{j['nom']} : {resume(controle(j, alt, niv))}")
t("fin")
