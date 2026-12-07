# ETDEL © 2026 — étude des fonds de la base : constat refait sur build/monde (lecture à la maille et du moteur)
import pickle

from commun import *

livre = mosaiques_livrees()
t("mosaïques livrées lues")
A = assembler(variante_regle("A"))
for z in (15, 13, 11, 9):
    a, b = livre[z], A[z]
    assert a[:2] == b[:2] and a[2].shape == b[2].shape and a[2].tobytes() == b[2].tobytes(), z
t("variante A recalculée = build/monde au bit près, 4 niveaux")
verifier_moteur(livre)
t("lecture du moteur = BathymetrieNiveaux.cotes sur 20 000 points")
jeux = [preparer_jeu(jeu_derives()), preparer_jeu(jeu_cellule())]
t("carte gravée")
res = {}
for lecture in ("maille", "moteur"):
    alt, niv = lire(livre, lecture)
    for j in jeux:
        r = controle(j, alt, niv)
        res[(lecture, j["nom"])] = r
        print(f"  {lecture:6s} {j['nom']:8s} : {resume(r)}")
    if lecture == "maille":
        base = controle(jeux[0], ALTB, np.full(ALTB.shape, 25))
        print(f"  face au MNT de la base : {resume(base)}")
        res["niv_maille"] = niv
# émergées : autre définition (au-dessus du ZH)
alt, niv = lire(livre, "maille")
f = res[("maille", "dérivés")]["faux"]
print("  émergées (alt > ZH du lieu) :", int((f & (alt > ZH)).sum()), "; (alt > PM95 constante 3,15) :",
      int((f & (alt > S['pm95'])).sum()))
pickle.dump({k: {kk: vv for kk, vv in v.items()} if isinstance(v, dict) else v for k, v in res.items()},
            open(ICI / "constat.pkl", "wb"))
t("fin")
