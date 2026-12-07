# ETDEL © 2026 — étude des fonds de la base : carte de situation des écarts « carte plus profonde que le fond » (A)
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from commun import *

SORTIE = Path(r"D:\CLAUDE_CODE\_SIMU\captures\monde_pyramide\fonds_base_ecarts_carte_fond_niveaux.png")
SORTIE.parent.mkdir(parents=True, exist_ok=True)
livre = mosaiques_livrees()
jeu = preparer_jeu(jeu_derives())
alt, niv = lire(livre, "maille")
faux = controle(jeu, alt, niv)["faux"]
COUL = {9: "#2a78d6", 11: "#eb6834", 13: "#1baf7a", 15: "#e34948"}
terre = (ALTB > PM).astype(float)
fig, axes = plt.subplots(1, 2, figsize=(16, 8.2), gridspec_kw={"width_ratios": [1.1, 1]})
for ax, (xa, xb, ya, yb), taille in ((axes[0], (bx0, bx1, by0, by1), 3), (axes[1], (597000, 623000, 461000, 479000), 9)):
    ax.imshow(np.where(terre, 0.82, 1.0), cmap="gray", vmin=0, vmax=1, origin="lower",
              extent=(bx0, bx1, by0, by1), interpolation="nearest")
    for m in S["maitres"]:
        ax.plot(*S["contour"][m].exterior.xy, color="#52514e", lw=1)
    for z in (9, 11, 13, 15):
        s = faux & (niv == z)
        ax.scatter(X[s], Y[s], s=taille, color=COUL[z], label=f"niveau {z} : {int(s.sum())} mailles", lw=0)
    ax.set_xlim(xa, xb)
    ax.set_ylim(ya, yb)
    ax.set_aspect("equal")
    ax.tick_params(labelsize=8)
    ax.set_xlabel("x Lambert Manche (m)", fontsize=9)
axes[0].set_ylabel("y Lambert Manche (m)", fontsize=9)
axes[0].legend(loc="lower left", fontsize=9, title="niveau qui répond (lecture à la maille)", title_fontsize=9)
axes[0].set_title("Base XX3SEINE : DRVAL1 plus profond que le fond du monde (5 294 mailles de 25 m, règle A)",
                  fontsize=10)
axes[1].set_title("Embouchure : raccord aux niveaux 13 et 15 (contours des maîtres en gris foncé)", fontsize=10)
for x, y, txt in ((618300, 465700, "Seine, MNT de l'estuaire\nhors de son contour"),
                  (603080, 472890, "plage du Havre"), (604000, 465000, "rive sud, MNT de l'estuaire\nhors contour"),
                  (601000, 475000, "Sainte-Adresse : base\nbilinéaire au 13")):
    axes[1].annotate(txt, (x, y), xytext=(x + 600, y + 1200), fontsize=8, arrowprops={"arrowstyle": "-", "lw": 0.6})
fig.text(0.01, 0.01, "Terre (gris) : MNT de la base au-dessus de la PM95 du lieu. Recalcul : scratchpad fonds_base/"
         "carte.py, build/monde f7d9cb5e1754. Ne pas utiliser pour la navigation.", fontsize=8)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(SORTIE, dpi=110)
print(SORTIE)
