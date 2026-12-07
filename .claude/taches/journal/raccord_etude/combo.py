# ETDEL © 2026 — étude du raccord : la combinaison recommandée, en mémoire : carte R3hcmonde2 (dérivés refaits), monde W puis
# T1b à la pente p75 bornée au plancher de cette carte ; borne de l'estran telle que produite et remise à −8,2 m
import sys

import sainte_adresse as SA          # importe commun, qui place le dépôt dans sys.path
from outils.monde_3d import grilles  # noqa: E402

grilles._base = SA._base_eau          # la marche de la toile se mesure sur la base « eau seule »
import toile as T                     # noqa: E402  (calcule la marche au bord à l'import)
grilles._base = SA._base_orig
from commun import *                  # noqa: E402

livre = mosaiques_livrees()
W = SA.monde_W(livre)
carte = preparer_jeu(jeu_derives(ICI / "sorties" / "R3hcmonde2" / "build" / "derives" / "base" / "derives_u3.gpkg"))
cellule = preparer_jeu(jeu_cellule(ICI / "sorties" / "R3hcmonde2" / "enc" / "XX3SEINE.000"))
remise = dict(carte, carte=np.where(carte["carte"] < 0, -8.2, carte["carte"]))
for nom, j in (("W seul, carte R3hcmonde2", carte),):
    for lecture in ("maille", "moteur"):
        alt, niv = lire(W, lecture)
        print(f"{nom}, {lecture} : {resume(controle(j, alt, niv))}")
for nom_j, j in (("borne −17,2 (produite)", carte), ("borne remise à −8,2", remise)):
    mos, info, L = T.corriger(W, T.PENTES["p75"], borne=True, plancher_=plancher(j["carte"]))
    print(f"=== W + T1b p75, plancher de la carte R3hcmonde2, {nom_j} : L p50 {np.median(L):.0f}, p90 "
          f"{np.percentile(L, 90):.0f}, max {L.max():.0f} m")
    for lecture in ("maille", "moteur"):
        alt, niv = lire(mos, lecture)
        for jj in ((j, cellule) if j is carte else (j,)):
            print(f"  {lecture}/{jj['nom']} : {resume(controle(jj, alt, niv))}")
    T.dire_marche(mos)
    T.realisme_toile(info, True)
    print(f"  tuiles dont la grille change (face au monde livré) : {T.tuiles_changees(mos)}")
t("fin")
