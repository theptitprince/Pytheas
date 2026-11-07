# ETDEL © 2026 — banc d'essais : mise en page PDF des fiches des navires (jalon J5b, matplotlib)
"""Mise en page des fiches des navires (`fiches.Fiche`) en PDF A4 portrait, quatre pages, avec matplotlib seul (extra
« banc » de pyproject.toml, moteur PDF et `PdfPages`, sans autre dépendance) :

1. résumé façon affiche de timonerie : identité, silhouettes (profil et vue de dessus, zone masquée sur l'avant),
   vitesses par position, girations et arrêts ;
2. livret de manœuvre — propulsion, machine, gouverne, propulseurs, girations tracées ;
3. arrêts (trajectoires, vitesse), zig-zags et conditions des essais ;
4. petits fonds, squat, vent, notes, références.

Chaque page porte la version de Pytheas, la date et la mention « ne pas utiliser pour la navigation » ; une valeur
ESTIME est marquée, et toute la fiche d'un navire estimé. `ecrire` rend le nombre de pages et les textes écrits sur
chaque page (essais). Avec `apercus`, chaque page est aussi écrite en PNG (contrôle de la mise en page)."""

from __future__ import annotations

import math
import textwrap
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from pytheas.banc_essais.fiches import MENTION, Fiche, Ligne, duree, metres, nombre

LARGEUR, HAUTEUR = 8.27, 11.69          # pouces, A4 portrait
MARGE = 0.055                           # fraction de la largeur
ENCRE = "#1b2a3a"
GRIS = "#5f6b78"
FILET = "#c9d1da"
FOND = "#eef2f6"
ACCENT = "#1f5fa8"
ESTIME = "#b85400"
TRIBORD = "#2e8b57"                     # vert : tribord
BABORD = "#c0392b"                      # rouge : bâbord
COULEURS_HT = {math.inf: "#1f5fa8", 2.0: "#2e8b57", 1.5: "#d08c00", 1.2: "#c0392b"}
TAILLE = 7.4                            # corps des tableaux (pt)
PAGES = 4
RESOLUTION_IMAGES = 300                 # points par pouce des vues des navires dans le PDF
CIEL = "#eef2f6"
HELICES = "#f1c40f"                     # repères des hélices et des propulseurs sur les vues de dessus
MER = "#a9c7de"
PLACE_VUES = 0.168                      # fraction de la hauteur de page réservée aux vues d'un navire
TEXTE_ZONE = 0.85                       # pouces, longueur du texte « zone masquée » sur le profil


@dataclass
class Resultat:
    chemin: Path
    pages: int
    textes: list[list[str]] = field(default_factory=list)
    apercus: list[Path] = field(default_factory=list)


class Page:
    """Une page A4 : textes en coordonnées de la figure (0 à 1), relevés pour les essais."""

    def __init__(self, plt, fiche: Fiche, numero: int, titre: str) -> None:
        self.fig = plt.figure(figsize=(LARGEUR, HAUTEUR), dpi=RESOLUTION_IMAGES)
        self.fiche = fiche
        self.numero = numero
        self.textes: list[str] = []
        self.entete(numero, titre)

    def texte(self, x: float, y: float, s: str, **kw):
        self.textes.append(s)
        kw.setdefault("color", ENCRE)
        kw.setdefault("fontsize", TAILLE)
        kw.setdefault("va", "top")
        return self.fig.text(x, y, s, **kw)

    def entete(self, numero: int, titre: str) -> None:
        f = self.fiche
        self.fig.patches.append(_rect(self.fig, 0.0, 0.952, 1.0, 0.048, ACCENT))
        taille = 15 if numero == 1 else 12
        taille = min(taille, 0.66 * LARGEUR * 72.0 / (0.6 * max(len(f.nom), 1)))
        self.texte(MARGE, 0.988, f.nom, fontsize=taille, weight="bold", color="white")
        sous_titre = f"{f.type_navire} — {titre}" if numero == 1 else titre
        self.texte(MARGE, 0.966, sous_titre, color="white",
                   fontsize=min(8.5, 0.68 * LARGEUR * 72.0 / (0.52 * max(len(sous_titre), 1))))
        self.texte(1 - MARGE, 0.988, "FICHE DE MANŒUVRE", fontsize=9, weight="bold", color="white", ha="right")
        self.texte(1 - MARGE, 0.970, f"Pytheas {f.version} — {f.date}", fontsize=7.5, color="white", ha="right")
        if f.estime:
            self.fig.patches.append(_rect(self.fig, 0.0, 0.932, 1.0, 0.020, ESTIME))
            self.texte(0.5, 0.947, "NAVIRE ESTIMÉ — toutes les valeurs de cette fiche sont ESTIME (aucun navire réel "
                                   "de la classe ne les a données)", fontsize=8, weight="bold", color="white",
                       ha="center")
        self.fig.patches.append(_rect(self.fig, 0.0, 0.0, 1.0, 0.036, FOND))
        self.texte(MARGE, 0.027, MENTION, fontsize=7.6, weight="bold", color=BABORD)
        self.texte(MARGE, 0.013, f"Pytheas {f.version} — ETDEL © 2026 — fiche générée le {f.date} par le banc "
                                 "d'essais (python -m pytheas.banc_essais --fiches) — valeurs recalculées à chaque "
                                 "version", fontsize=6.3, color=GRIS)
        self.texte(1 - MARGE, 0.027, f"{numero}/{PAGES}", fontsize=8, color=GRIS, ha="right")

    def verifier(self, y: float) -> None:
        """Relève un débordement sur le pied de page (contrôlé par les essais)."""
        if y < 0.038:
            self.textes.append(f"DÉBORDEMENT page {self.numero} ({y:.3f})")

    @property
    def haut(self) -> float:
        return 0.922 if self.fiche.estime else 0.940

    def titre(self, y: float, s: str, x: float = MARGE, largeur: float = 1 - 2 * MARGE) -> float:
        self.texte(x, y, s, fontsize=9.5, weight="bold", color=ACCENT)
        self.fig.lines.append(_ligne(self.fig, x, x + largeur, y - 0.016, ACCENT, 0.8))
        return y - 0.022

    def paragraphe(self, x: float, y: float, s: str, largeur: float, taille: float = TAILLE, interligne: float = 1.32,
                   em: float = 0.5, **kw) -> float:
        self.texte(x, y, "\n".join(enrouler(s, largeur, taille, em)), fontsize=taille, linespacing=interligne, **kw)
        return y - hauteur_paragraphe(s, largeur, taille, interligne, em)

    def lignes(self, x: float, y: float, lignes: list[Ligne], largeur: float, part_libelle: float = 0.47,
               taille: float = TAILLE) -> float:
        """Tableau à deux colonnes (libellé, valeur), valeur ESTIME marquée."""
        h = taille * 1.55 / 72.0 / HAUTEUR
        xv = x + part_libelle * largeur
        marque = 0.052 * taille / TAILLE                 # place de la marque ESTIME, à droite
        for i, l in enumerate(lignes):
            libelle = enrouler(l.libelle, part_libelle * largeur - 0.006, taille)
            valeur = enrouler(l.valeur, (1 - part_libelle) * largeur - marque, taille)
            n = max(len(libelle), len(valeur))
            hauteur = h * n
            if i % 2 == 0:
                self.fig.patches.append(_rect(self.fig, x - 0.004, y - hauteur + 0.0015, largeur + 0.008, hauteur,
                                              FOND))
            self.texte(x, y - 0.0015, "\n".join(libelle), fontsize=taille, color=GRIS, linespacing=1.32)
            self.texte(xv, y - 0.0015, "\n".join(valeur), fontsize=taille, linespacing=1.32)
            if l.estime:
                self.texte(x + largeur, y - 0.0015, "ESTIME", fontsize=taille - 1.2, color=ESTIME, weight="bold",
                           ha="right")
            y -= hauteur
        return y - 0.004

    def tableau(self, x: float, y: float, entetes: list[str], rangees: list[list[str]], largeurs: list[float],
                taille: float = TAILLE, alignements: str | None = None, marques: list[bool] | None = None) -> float:
        """Tableau à colonnes de largeurs données (fractions de la page) ; `marques` : rangées ESTIME (marque à
        droite)."""
        h = taille * 1.6 / 72.0 / HAUTEUR
        alignements = alignements or ("l" + "r" * (len(entetes) - 1))
        total = sum(largeurs)
        lignes_entete = max(len(enrouler(e, w - 0.006, taille)) for e, w in zip(entetes, largeurs))
        he = h * lignes_entete
        self.fig.patches.append(_rect(self.fig, x - 0.004, y - he + 0.0015, total + 0.008, he, "#dde6f0"))
        xc = x
        for e, w, a in zip(entetes, largeurs, alignements):
            self.texte(xc + (w - 0.006 if a == "r" else 0.0), y - 0.0015, "\n".join(enrouler(e, w - 0.006, taille)),
                       fontsize=taille, weight="bold", ha="right" if a == "r" else "left", linespacing=1.25)
            xc += w
        y -= he
        for i, r in enumerate(rangees):
            cellules = [enrouler(c, w - 0.008, taille) for c, w in zip(r, largeurs)]
            hr = h * max(len(c) for c in cellules)
            if i % 2 == 1:
                self.fig.patches.append(_rect(self.fig, x - 0.004, y - hr + 0.0015, total + 0.008, hr, FOND))
            xc = x
            for c, w, a in zip(cellules, largeurs, alignements):
                self.texte(xc + (w - 0.006 if a == "r" else 0.0), y - 0.0015, "\n".join(c), fontsize=taille,
                           ha="right" if a == "r" else "left", linespacing=1.3)
                xc += w
            if marques and marques[i]:
                self.texte(x + total + 0.004, y - 0.0015, "ESTIME", fontsize=taille - 1, color=ESTIME, weight="bold")
            y -= hr
        self.fig.lines.append(_ligne(self.fig, x - 0.004, x + total + 0.004, y + 0.0015, FILET, 0.6))
        return y - 0.006

    def axes(self, x: float, y_haut: float, largeur: float, hauteur: float):
        ax = self.fig.add_axes((x, y_haut - hauteur, largeur, hauteur))
        ax.tick_params(labelsize=6.5, colors=GRIS, length=2.5)
        for cote in ax.spines.values():
            cote.set_color(FILET)
        ax.grid(True, color=FILET, linewidth=0.5)
        return ax


def _rect(fig, x, y, w, h, couleur):
    from matplotlib.patches import Rectangle
    return Rectangle((x, y), w, h, transform=fig.transFigure, facecolor=couleur, edgecolor="none", zorder=-5)


def _ligne(fig, x0, x1, y, couleur, epaisseur):
    from matplotlib.lines import Line2D
    return Line2D([x0, x1], [y, y], transform=fig.transFigure, color=couleur, linewidth=epaisseur)


def enrouler(s: str, largeur: float, taille: float, em: float = 0.55) -> list[str]:
    """Lignes d'au plus `largeur` (fraction de la page) en DejaVu Sans à `taille` pt, de largeur moyenne `em` par
    caractère (0,55 em : chiffres et cellules courtes ; 0,5 em : texte courant)."""
    caracteres = max(8, int(largeur * LARGEUR * 72.0 / (em * taille)))
    sortie = []
    for paragraphe in s.split("\n"):
        sortie += textwrap.wrap(paragraphe, caracteres) or [""]
    return sortie


def hauteur_paragraphe(s: str, largeur: float, taille: float = TAILLE, interligne: float = 1.32, em: float = 0.5) -> float:
    """Hauteur (fraction de la page) que prend `Page.paragraphe`, marge du dessous comprise."""
    return len(enrouler(s, largeur, taille, em)) * taille * interligne / 72.0 / HAUTEUR + 0.004


# --- Silhouettes ---------------------------------------------------------------------------------------------------------
def contour_plan(s: dict) -> tuple[np.ndarray, np.ndarray]:
    """Contour de la coque vue de dessus (x avant, y tribord), forme simple tirée de L_OA, B et C_b : arrière droit,
    corps parallèle, avant arrondi d'autant plus long que C_b est petit (dessin, sans valeur hydrodynamique)."""
    L, B, C_b = s["L_OA"], s["B"], s["C_b"]
    x_ar, x_av = -0.5 * L, 0.5 * L
    avant = L * min(0.45, max(0.12, 0.12 + 1.1 * (0.82 - C_b)))
    arriere = L * min(0.25, max(0.05, 0.05 + 0.6 * (0.82 - C_b)))
    t = np.linspace(0.0, 1.0, 40)
    x_arr = x_ar + arriere * t                                   # arrière : de la voûte au corps parallèle
    y_arr = 0.5 * B * (0.72 + 0.28 * np.sqrt(np.clip(1.0 - (1.0 - t) ** 2, 0.0, 1.0)))
    x_avt = x_av - avant + avant * t                             # avant : du corps parallèle à l'étrave
    y_avt = 0.5 * B * np.sqrt(np.clip(1.0 - t ** 2, 0.0, 1.0))
    x = np.concatenate([x_arr, x_avt, x_avt[::-1], x_arr[::-1]])
    y = np.concatenate([y_arr, y_avt, -y_avt[::-1], -y_arr[::-1]])
    return x, y


def dessiner_profil(ax, f: Fiche, exageration: float = 2.0) -> None:
    s, d = f.silhouette, f.dimensions
    L, T, fb = s["L_OA"], s["T"], s["franc_bord"]
    k = exageration
    x_ar, x_av = -0.5 * L, 0.5 * L
    ax.fill_between([x_ar, x_av], -T * k, 0, color="#7c8a99", linewidth=0)
    ax.fill([x_ar, x_av, x_av + 0.02 * L, x_ar], [0, 0, fb * k, fb * k], color="#34495e", linewidth=0)
    ax.fill([s["chateau_arriere"], s["chateau_avant"], s["chateau_avant"], s["chateau_arriere"]],
            [fb * k, fb * k, (fb + s["chateau_hauteur"]) * k, (fb + s["chateau_hauteur"]) * k], color="#e8e2d0",
            edgecolor="#34495e", linewidth=0.6)
    if s.get("mat_avant"):
        ax.plot([x_av - 0.04 * L] * 2, [fb * k, (fb + 0.6 * s["chateau_hauteur"]) * k], color="#34495e", lw=1)
    xo, ho = s["x_oeil"], s["hauteur_oeil"]
    masque = d["zone_masquee"]
    x_mer = x_av + 0.02 * L + masque
    ax.plot([xo, x_mer], [ho * k, 0.0], color=BABORD, lw=0.8, ls="--")
    ax.plot([xo], [ho * k], marker="o", ms=3.5, color=BABORD)
    ax.axhline(0.0, color=ACCENT, lw=0.8)
    ax.annotate("", xy=(x_av, -0.25 * T * k), xytext=(x_mer, -0.25 * T * k),
                arrowprops=dict(arrowstyle="<->", color=BABORD, lw=0.8))
    ax.text(0.5 * (x_av + x_mer), -0.45 * T * k, f"zone masquée {nombre(masque, 0)} m", color=BABORD, fontsize=6.5,
            ha="center", va="top")
    ax.text(xo, ho * k + 1.5 * k, f"œil {nombre(ho, 1)} m", color=BABORD, fontsize=6.5, ha="center", va="bottom")
    ax.set_xlim(x_ar - 0.02 * L, max(x_av + 0.06 * L, x_mer + 0.03 * L))
    ax.set_ylim(-T * k * 1.15, (max(ho, fb + s["chateau_hauteur"]) + 6) * k)
    ax.set_aspect("equal")
    ax.axis("off")


def dessiner_plan(ax, f: Fiche, x_max: float) -> None:
    s = f.silhouette
    L, B = s["L_OA"], s["B"]
    x, y = contour_plan(s)
    ax.fill(x, y, color="#34495e", linewidth=0)
    ax.fill([s["chateau_arriere"], s["chateau_avant"], s["chateau_avant"], s["chateau_arriere"]],
            [-0.42 * B, -0.42 * B, 0.42 * B, 0.42 * B], color="#e8e2d0", linewidth=0)
    ya = s["y_aileron"]
    ax.plot([s["x_oeil"]] * 2, [-ya, ya], color="#e8e2d0", lw=2.2, solid_capstyle="butt")
    ax.plot([s["x_oeil"]], [0.0], marker="o", ms=3.5, color=BABORD)
    for yp in s["helices_y"]:
        ax.plot([-0.5 * L + 0.01 * L], [yp], marker="|", ms=6, color="#f1c40f", mew=1.5)
    for xp in s["propulseurs_x"]:
        ax.plot([xp, xp], [-0.3 * B, 0.3 * B], color="#f1c40f", lw=1.2)
    ax.set_xlim(-0.5 * L - 0.02 * L, x_max)
    ax.set_ylim(-0.75 * B, 0.75 * B)
    ax.set_aspect("equal")
    ax.axis("off")


def poser_vues(p: Page, f: Fiche, y: float) -> float:
    """Profil et dessus d'après le modèle 3D du navire, à la même échelle, l'un sous l'autre ou côte à côte (la plus grande échelle
    l'emporte : un petit navire n'occupe pas toute la largeur), dans la place réservée sous `y` ; rend le bas des vues."""
    s, d = f.silhouette, f.dimensions
    profil, dessus = s["vues"]["profil"], s["vues"]["dessus"]
    L, masque = s["L_OA"], d["zone_masquee"]
    x_mer = 0.5 * L + masque
    x0 = min(profil["x"][0], dessus["x"][0])
    x1 = max(profil["x"][1], dessus["x"][1], x_mer + 0.03 * L)
    dp, dd = profil["h"][1] - profil["h"][0], dessus["h"][1] - dessus["h"][0]
    largeur, hauteur, ecart = (1 - 2 * MARGE) * LARGEUR, PLACE_VUES * HAUTEUR, 0.08    # pouces
    for _ in range(2):      # une flèche trop courte a son texte à droite : la place qu'il prend dépend de l'échelle, et réciproquement
        dx = x1 - x0
        empilees = min(largeur / dx, (hauteur - ecart) / (dp + dd))
        cote_a_cote = min((largeur - ecart) / (2 * dx), hauteur / max(dp, dd))
        e = cote_a_cote if cote_a_cote > 1.05 * empilees else empilees
        if masque * e < TEXTE_ZONE:
            x1 = max(x1, x_mer + (TEXTE_ZONE + 0.05) / e)
    x_milieu = 0.5 * (x0 + x1)

    def axes(gauche: float, haut: float, large: float, vue: dict, echelle: float):
        """Axes de `large` pouces de large à `haut` (fractions de page), en mètres à `echelle` pouces par mètre."""
        haute = (vue["h"][1] - vue["h"][0]) * echelle
        ax = p.fig.add_axes((gauche, haut - haute / HAUTEUR, large / LARGEUR, haute / HAUTEUR))
        ax.set_xlim(x_milieu - 0.5 * large / echelle, x_milieu + 0.5 * large / echelle)
        ax.set_ylim(*vue["h"])
        ax.axis("off")
        return ax

    if e == cote_a_cote:
        colonne = 0.5 * (largeur - ecart)
        ax_profil = axes(MARGE, y - 0.5 * max(dd - dp, 0.0) * e / HAUTEUR, colonne, profil, e)
        ax_dessus = axes(MARGE + (colonne + ecart) / LARGEUR, y - 0.5 * max(dp - dd, 0.0) * e / HAUTEUR, colonne, dessus, e)
        bas = y - max(dp, dd) * e / HAUTEUR
    else:
        ax_profil = axes(MARGE, y, largeur, profil, e)
        haut_dessus = y - (dp * e + ecart) / HAUTEUR
        ax_dessus = axes(MARGE, haut_dessus, largeur, dessus, e)
        bas = haut_dessus - dd * e / HAUTEUR
    _dessiner_vue_profil(ax_profil, f, x_mer, e)
    _dessiner_vue_dessus(ax_dessus, f)
    return bas


def _image(ax, vue: dict) -> None:
    import matplotlib.pyplot as plt

    ax.imshow(plt.imread(vue["image"]), extent=(*vue["x"], *vue["h"]), origin="upper", aspect="auto", zorder=2)


def _dessiner_vue_profil(ax, f: Fiche, x_mer: float, echelle: float) -> None:
    s, d = f.silhouette, f.dimensions
    vue, L = s["vues"]["profil"], s["L_OA"]
    bas, haut = vue["h"]
    xlim, ylim = ax.get_xlim(), ax.get_ylim()
    ax.axhspan(0.0, haut, color=CIEL, lw=0, zorder=1)
    _image(ax, vue)
    ax.axhspan(bas, 0.0, color=MER, alpha=0.45, lw=0, zorder=3)
    ax.axhline(0.0, color=ACCENT, lw=0.8, zorder=4)
    xo, ho, masque = s["x_oeil"], s["hauteur_oeil"], d["zone_masquee"]
    ax.plot([xo, x_mer], [ho, 0.0], color=BABORD, lw=0.8, ls="--", zorder=5)
    ax.plot([xo], [ho], marker="o", ms=3.5, color=BABORD, zorder=6)
    fond = dict(facecolor="white", alpha=0.8, edgecolor="none", pad=0.8)
    ax.text(xo, ho + 0.06 / echelle, f"œil {nombre(ho, 1)} m", color=BABORD, fontsize=6.5, ha="center", va="bottom", bbox=fond,
            zorder=6)
    y_fleche = bas * 0.35
    ax.annotate("", xy=(0.5 * L, y_fleche), xytext=(x_mer, y_fleche), arrowprops=dict(arrowstyle="<->", color=BABORD, lw=0.8), zorder=6)
    texte = f"zone masquée {nombre(masque, 0)} m"
    if masque * echelle < TEXTE_ZONE:          # flèche trop courte : texte à sa droite
        ax.text(x_mer + 0.05 / echelle, y_fleche, texte, color=BABORD, fontsize=6.5, ha="left", va="center", bbox=fond, zorder=6)
    else:
        ax.text(0.5 * L + 0.5 * masque, y_fleche, texte, color=BABORD, fontsize=6.5, ha="center", va="center", bbox=fond, zorder=6)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)


def _dessiner_vue_dessus(ax, f: Fiche) -> None:
    s = f.silhouette
    vue, L, B = s["vues"]["dessus"], s["L_OA"], s["B"]
    xlim, ylim = ax.get_xlim(), ax.get_ylim()
    ax.axhspan(*vue["h"], color=CIEL, lw=0, zorder=1)
    _image(ax, vue)
    ax.plot([s["x_oeil"]], [0.0], marker="o", ms=3.5, color=BABORD, zorder=6)
    for yp in s["helices_y"]:
        ax.plot([-0.5 * L + 0.01 * L], [-yp], marker="|", ms=6, color=HELICES, mew=1.5, zorder=5)
    for xp in s["propulseurs_x"]:
        ax.plot([xp, xp], [-0.3 * B, 0.3 * B], color=HELICES, lw=1.2, zorder=5)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)


# --- Graphiques -------------------------------------------------------------------------------------------------------------
def _couleur(sens: int) -> str:
    return TRIBORD if sens > 0 else BABORD


def tracer_girations(ax, girations, titre: str = "", marques: bool = True) -> None:
    for g in girations:
        style = "-" if g.vitesse == "service" else "--"
        ax.plot(g.y, g.x, ls=style, lw=1.1, color=_couleur(g.sens),
                label=f"{g.vitesse}, {nombre(g.V0_noeuds, 1)} nd, {'Td' if g.sens > 0 else 'Bd'}")
        if marques and g.diametre_tactique is not None:
            i = int(np.argmin(np.abs(np.abs(np.unwrap(np.arctan2(np.gradient(g.y), np.gradient(g.x)))) - math.pi)))
            ax.plot([g.y[i]], [g.x[i]], marker="o", ms=2.5, color=_couleur(g.sens))
    cadrer(ax, [g.y for g in girations], [g.x for g in girations], 0.20)
    ax.set_xlabel("transfert (m, > 0 sur tribord)", fontsize=6.5, color=GRIS)
    ax.set_ylabel("avance (m)", fontsize=6.5, color=GRIS)
    if titre:
        ax.set_title(titre, fontsize=7.5, color=ENCRE, loc="left")
    ax.legend(fontsize=5.8, frameon=False, loc="upper center", ncol=2)


def cadrer(ax, xs, ys, marge_haut: float = 0.0) -> None:
    """Limites d'axes à échelle égale (1 m = 1 m) qui contiennent les courbes et remplissent le cadre de l'axe, avec
    `marge_haut` (fraction) libre en haut pour la légende."""
    x = np.concatenate([np.asarray(v, dtype=float) for v in xs])
    y = np.concatenate([np.asarray(v, dtype=float) for v in ys])
    x0, x1, y0, y1 = float(np.min(x)), float(np.max(x)), float(np.min(y)), float(np.max(y))
    dx, dy = max(x1 - x0, 1.0) * 1.08, max(y1 - y0, 1.0) * (1.06 + marge_haut)
    boite = ax.get_position()
    rapport = (boite.height * HAUTEUR) / (boite.width * LARGEUR)
    if dy / dx > rapport:
        dx = dy / rapport
    else:
        dy = dx * rapport
    cx = 0.5 * (x0 + x1)
    bas = y0 - 0.03 * (y1 - y0)
    ax.set_xlim(cx - 0.5 * dx, cx + 0.5 * dx)
    ax.set_ylim(bas, bas + dy)
    ax.set_aspect("equal", adjustable="box")


def tracer_arrets_trajectoire(ax, arrets) -> None:
    for a, c in zip(arrets, (BABORD, ACCENT)):
        ax.plot(a.y, a.x, color=c, lw=1.1, label=a.titre)
        if a.arrete and a.ecart is not None:
            ax.plot([a.ecart], [a.avance], marker="o", ms=3, color=c)
    ecart = max(max(float(np.max(np.abs(a.y))) for a in arrets), 0.12 * max(float(np.max(a.x)) for a in arrets))
    ax.set_xlim(-1.4 * ecart, 1.4 * ecart)
    ax.set_xlabel("écart (m, > 0 sur tribord ; échelle dilatée)", fontsize=6.5, color=GRIS)
    ax.set_ylabel("avance (m)", fontsize=6.5, color=GRIS)
    ax.legend(fontsize=6, frameon=False, loc="lower right")


def tracer_arrets_vitesse(ax, arrets) -> None:
    for a, c in zip(arrets, (BABORD, ACCENT)):
        ax.plot(a.t / 60.0, a.vitesse_noeuds, color=c, lw=1.1, label=a.titre)
    ax.set_ylim(bottom=0.0)
    ax.axhline(0.0, color=GRIS, lw=0.6)
    ax.set_xlabel("temps (min)", fontsize=6.5, color=GRIS)
    ax.set_ylabel("vitesse longitudinale (nœuds)", fontsize=6.5, color=GRIS)
    ax.legend(fontsize=6, frameon=False, loc="upper right")


def tracer_zigzag(ax, z) -> None:
    ax.plot(z.t / 60.0, z.cap_deg, color=ACCENT, lw=1.1, label="écart de cap (°)")
    ax.plot(z.t / 60.0, z.barre_deg, color=GRIS, lw=0.9, ls="--", label="barre (°, > 0 Td)")
    for v in (z.angle_deg, -z.angle_deg):
        ax.axhline(v, color=FILET, lw=0.6)
    ax.set_title(f"Zig-zag {z.angle_deg}°/{z.angle_deg}°, {'tribord' if z.sens > 0 else 'bâbord'} d'abord, "
                 f"{nombre(z.V0_noeuds, 1)} nœuds", fontsize=7.5, color=ENCRE, loc="left")
    ax.set_xlabel("temps (min)", fontsize=6.5, color=GRIS)
    ax.legend(fontsize=6, frameon=False, loc="lower right", bbox_to_anchor=(1.0, 0.98), ncol=2, borderaxespad=0.0)


# --- Contenu des pages ------------------------------------------------------------------------------------------------------
def non_calcule(f: Fiche, partie: str) -> bool:
    return partie not in f.parties


def rangees_vitesses(f: Fiche, puissance: bool) -> tuple[list[str], list[list[str]], list[float], list[bool]]:
    pas = any(v.pas is not None for v in f.vitesses)
    modes = any(v.mode for v in f.vitesses)
    entetes = (["Mode"] if modes else []) + ["Position", "Ordre", "Régime atteint"] + (["Pas"] if pas else []) \
        + ["Vitesse"] + (["Puissance"] if puissance else [])
    rangees, marques = [], []
    for v in f.vitesses:
        vitesse = "—" if v.vitesse_noeuds is None else f"{nombre(v.vitesse_noeuds, 1)} nd" + (" *" if v.route_supposee
                                                                                              else "")
        r = ([v.mode] if modes else []) + [v.position, v.ordre, f"{nombre(v.regime_tr_min, 1)} tr/min"]
        if pas:
            r.append("—" if v.pas is None else f"{nombre(100 * v.pas, 1)} %")
        r.append(vitesse)
        if puissance:
            r.append("—" if v.puissance_kW is None else f"{nombre(v.puissance_kW, 0)} kW")
        rangees.append(r)
        marques.append(f.estime)
    return entetes, rangees, marques


def _largeurs(rangees: list[list[str]], total: float) -> list[float]:
    """Colonnes à la mesure de leur plus long contenu, pour tenir sur une ligne : « Très lentement en arrière » à côté de
    « 100 % » selon la propulsion."""
    mesures = [max(len(c) for c in colonne) + 1 for colonne in zip(*rangees)]
    return [total * m / sum(mesures) for m in mesures]


def rangees_girations(girations) -> list[list[str]]:
    rangees = []
    for g in girations:
        rangees.append([f"{g.vitesse}, {'tribord' if g.sens > 0 else 'bâbord'}", f"{nombre(g.V0_noeuds, 1)} nd",
                        f"{nombre(abs(g.barre_deg), 0)}°", metres(g.avance), metres(None if g.transfert is None
                                                                                     else abs(g.transfert)),
                        metres(g.diametre_tactique), duree(g.t90), duree(g.t180)])
    return rangees


ENTETES_GIRATION = ["Vitesse, bord", "V₀", "Barre", "Avance (90°)", "Transfert (90°)", "Diamètre tactique",
                    "90°", "180°"]
LARGEURS_GIRATION = [0.135, 0.06, 0.05, 0.145, 0.145, 0.155, 0.09, 0.09]


def page_1(plt, f: Fiche) -> Page:
    p = Page(plt, f, 1, "Résumé (affiche de timonerie)")
    y = p.haut
    d = f.dimensions
    if f.silhouette.get("vues"):
        p.texte(MARGE, y - 0.004, "Profil et vue de dessus du modèle 3D du navire, à la même échelle ; œil de l'officier et droite "
                                  "qui rase l'étrave ; en bleu, sous la flottaison", fontsize=6.5, color=GRIS)
        y = poser_vues(p, f, y - 0.016) - 0.006
    else:
        # Silhouettes : même échelle horizontale pour le profil et la vue de dessus.
        ax = p.fig.add_axes((MARGE, y - 0.108, 1 - 2 * MARGE, 0.098))
        dessiner_profil(ax, f)
        p.texte(MARGE, y - 0.004, "Profil (hauteurs ×2) et vue de dessus, à l'échelle de navire.toml ; œil de l'officier "
                                  "et droite qui rase l'étrave", fontsize=6.5, color=GRIS)
        ax2 = p.fig.add_axes((MARGE, y - 0.180, 1 - 2 * MARGE, 0.07))
        dessiner_plan(ax2, f, ax.get_xlim()[1])
        y -= 0.19
    # Colonne gauche : identité ; colonne droite : machine et gouverne.
    gauche, droite, demi = MARGE, 0.525, 0.42
    yg = p.titre(y, "Navire", gauche, demi)
    yg = p.lignes(gauche, yg, f.identite, demi, part_libelle=0.50, taille=6.9)
    yd = p.titre(y, "Machine et gouverne", droite, demi)
    resume = f.machine[:2] + f.gouverne[1:] + [l for l in f.propulseurs if l.libelle != "Efficacité en route"][:2]
    yd = p.lignes(droite, yd, resume, demi, part_libelle=0.30, taille=6.9)
    y = min(yg, yd) - 0.004
    # Vitesses et girations.
    yg = p.titre(y, "Vitesses (route établie, eau profonde)", gauche, demi)
    if non_calcule(f, "vitesses"):
        yg = p.paragraphe(gauche, yg, "non calculé", demi)
    else:
        entetes, rangees, marques = rangees_vitesses(f, False)
        if "Mode" in entetes:              # résumé : mode manœuvre seulement, puis arrière
            garder = [i for i, v in enumerate(f.vitesses) if v.mode != "combiné"]
            rangees = [rangees[i][1:] for i in garder]
            marques = [marques[i] for i in garder]
            entetes = entetes[1:]
        yg = p.tableau(gauche, yg, entetes, rangees, _largeurs(rangees, demi), taille=6.9, marques=marques)
        if any(v.route_supposee for v in f.vitesses):
            yg = p.paragraphe(gauche, yg, "* en arrière : route droite supposée, vitesse indicative."
                              + (" Mode combiné : page 2." if any(v.mode == "combiné" for v in f.vitesses) else ""),
                              demi, 6.3, color=GRIS)
    yd = p.titre(y, "Girations barre toute", droite, demi)
    if f.girations:
        ax = p.axes(droite + 0.06, yd - 0.004, demi - 0.075, max(0.10, yd - yg - 0.03) if yd - yg > 0.13 else 0.13)
        tracer_girations(ax, f.girations)
        yd -= ax.get_position().height + 0.035
    else:
        yd = p.paragraphe(droite, yd, "non calculé", demi)
    y = min(yg, yd) - 0.004
    # Girations (tableau) et arrêts.
    y = p.titre(y, "Girations (barre toute, régime constant, eau profonde)")
    if f.girations:
        y = p.tableau(MARGE, y, ENTETES_GIRATION, rangees_girations(f.girations), LARGEURS_GIRATION, taille=6.9,
                      marques=[f.estime] * len(f.girations))
    else:
        y = p.paragraphe(MARGE, y, "non calculé", 1 - 2 * MARGE)
    y = p.titre(y, "Arrêts depuis la vitesse de service")
    if f.arrets:
        entetes, rangees, largeurs, alignements = _tableau_arrets(f)
        y = p.tableau(MARGE, y, entetes, rangees, largeurs, taille=6.9, alignements=alignements,
                      marques=[f.estime] * len(f.arrets))
    else:
        y = p.paragraphe(MARGE, y, "non calculé", 1 - 2 * MARGE)
    # Zig-zags et squat en une ligne chacun.
    y = p.titre(y, "En bref")
    bref = []
    if f.zigzags:
        z = {(z.angle_deg, z.sens): z for z in f.zigzags}
        bref.append(Ligne("Zig-zags (1er ; 2e dépassement, tribord d'abord)",
                          " — ".join(f"{a}°/{a}° : {nombre(z[(a, 1)].d1, 1)}° ; {nombre(z[(a, 1)].d2, 1)}°"
                                     for a in (10, 20) if (a, 1) in z), f.estime))
    if f.petits_fonds:
        pf = {q.h_T: q for q in f.petits_fonds}
        g = [q for q in f.petits_fonds if q.giration is not None]
        if g:
            bref.append(Ligne("Petits fonds (régime de manœuvre gardé) : diamètre tactique",
                              " ; ".join(f"h/T {nombre(q.h_T, 1)} : {metres(q.giration.diametre_tactique)}"
                                         for q in g[-2:]), f.estime))
        del pf
    if f.squat:
        sq = f.squat
        i = sq["h_T"].index(1.2)
        j = len(sq["vitesses"]) - 1
        k = sq["vitesses"].index(8.0) if 8.0 in sq["vitesses"] else 0
        bref.append(Ligne(f"Squat (Barrass) à h/T = 1,2, {sq['extremite']}",
                          f"{nombre(sq['valeurs'][i][k], 2)} m à {nombre(sq['vitesses'][k], 0)} nœuds ; "
                          f"{nombre(sq['valeurs'][i][j], 2)} m à {nombre(sq['vitesses'][j], 0)} nœuds", f.estime))
    y = p.lignes(MARGE, y, bref, 1 - 2 * MARGE, part_libelle=0.36, taille=6.9)
    p.verifier(y)
    return p


def _tableau_arrets(f: Fiche):
    entetes = ["Manœuvre", "Ordre", "V₀", "Course (track reach)", "Avance", "Écart latéral", "Temps", "Cap"]
    rangees = []
    for a in f.arrets:
        if a.seuils:
            libelle, t, s, x, yy = a.seuils[-1]
            rangees.append([f"{a.titre} → {libelle}", a.ordre, f"{nombre(a.V0_noeuds, 1)} nd", metres(s), _m(x),
                            _m(yy), duree(t), "—"])
        else:
            rangees.append([a.titre, a.ordre, f"{nombre(a.V0_noeuds, 1)} nd", metres(a.course), _m(a.avance),
                            _m(a.ecart), duree(a.t_s),
                            "—" if a.delta_psi_deg is None else f"{nombre(a.delta_psi_deg, 0)}°"])
    return entetes, rangees, [0.18, 0.17, 0.06, 0.15, 0.09, 0.09, 0.085, 0.05], "llrrrrrr"


def _m(x: float | None) -> str:
    return "—" if x is None else metres(x).split(" (")[0]


def page_2(plt, f: Fiche) -> Page:
    p = Page(plt, f, 2, "Livret de manœuvre : propulsion, gouverne, girations")
    y = p.haut
    y = p.titre(y, "1. Machine et hélices")
    y = p.lignes(MARGE, y, f.machine, 1 - 2 * MARGE, part_libelle=0.22)
    y = p.titre(y, "2. Vitesses par position du " + ("transmetteur (crans)" if f.crans else "levier"))
    if non_calcule(f, "vitesses"):
        y = p.paragraphe(MARGE, y, "non calculé", 1 - 2 * MARGE)
    else:
        entetes, rangees, marques = rangees_vitesses(f, True)
        y = p.tableau(MARGE, y, entetes, rangees, _largeurs(rangees, 1 - 2 * MARGE - 0.06), marques=marques)
        y = p.paragraphe(MARGE, y, "Route droite établie (u̇ = 0), eau profonde, air calme, machine du navire telle "
                                   "qu'elle est jouée (régulateur, limiteur de couple, régulation de charge) ; régime, "
                                   "pas et puissance absorbée par les hélices au point établi. * En arrière : route "
                                   "droite supposée (l'effet latéral de l'hélice en arrière est ignoré), vitesse "
                                   "indicative.", 1 - 2 * MARGE, 6.5, color=GRIS)
    y = p.titre(y, "3. Temps de réponse et d'inversion")
    y = p.lignes(MARGE, y, f.temps_machine or [Ligne("Temps de la machine", "non calculé")], 1 - 2 * MARGE,
                 part_libelle=0.48)
    y = p.titre(y, "4. Gouverne et propulseurs")
    y = p.lignes(MARGE, y, f.gouverne + f.propulseurs, 1 - 2 * MARGE, part_libelle=0.30)
    y = p.titre(y, "5. Girations, barre toute, eau profonde")
    if f.girations:
        y = p.tableau(MARGE, y, ENTETES_GIRATION, rangees_girations(f.girations), LARGEURS_GIRATION,
                      marques=[f.estime] * len(f.girations))
        hauteur = max(0.06, y - 0.095)                # les tracés prennent ce que laissent les tableaux, longs à pas variable
        for k, vitesse in enumerate(("service", "manœuvre")):
            g = [x for x in f.girations if x.vitesse == vitesse]
            if not g:
                continue
            ax = p.axes(MARGE + 0.04 + k * 0.46, y - 0.02, 0.40, hauteur)
            tracer_girations(ax, g, f"Vitesse de {vitesse} ({nombre(g[0].V0_noeuds, 1)} nœuds)")
        y -= hauteur + 0.05
    else:
        y = p.paragraphe(MARGE, y, "non calculé", 1 - 2 * MARGE)
    p.verifier(y)
    return p


def page_3(plt, f: Fiche) -> Page:
    p = Page(plt, f, 3, "Livret de manœuvre : arrêts et zig-zags")
    y = p.haut
    y = p.titre(y, "6. Arrêts depuis la vitesse de service")
    if f.arrets:
        entetes, rangees, largeurs, alignements = _tableau_arrets(f)
        y = p.tableau(MARGE, y, entetes, rangees, largeurs, alignements=alignements,
                      marques=[f.estime] * len(f.arrets))
        erre = next((a for a in f.arrets if a.seuils), None)
        if erre is not None:
            lignes = [Ligne(f"Arrêt en erre : vitesse réduite à {libelle}",
                            f"{duree(t)} ; course {metres(s)} ; écart {metres(yy)}", f.estime)
                      for libelle, t, s, x, yy in erre.seuils]
            y = p.lignes(MARGE, y, lignes, 1 - 2 * MARGE, part_libelle=0.40)
        urgence = f.arrets[0]
        y = p.paragraphe(MARGE, y, f"Arrêt d'urgence : ordre {urgence.ordre} donné à t = 0, arrêt au premier instant "
                                   "où la vitesse longitudinale s'annule ; course mesurée sur la trajectoire du milieu. "
                                   "Arrêt en erre : Stop à t = 0, sans barre.", 1 - 2 * MARGE, 6.5, color=GRIS)
        hauteur = 0.18
        ax = p.axes(MARGE + 0.05, y - 0.01, 0.36, hauteur)
        tracer_arrets_trajectoire(ax, f.arrets)
        ax = p.axes(MARGE + 0.50, y - 0.01, 0.40, hauteur)
        tracer_arrets_vitesse(ax, f.arrets)
        y -= hauteur + 0.05
    else:
        y = p.paragraphe(MARGE, y, "non calculé", 1 - 2 * MARGE)
    y = p.titre(y, "7. Zig-zags (MSC.137(76)), vitesse de service")
    conditions = ["– " + c for c in f.conditions]
    if f.zigzags:
        rangees = [[f"{z.angle_deg}°/{z.angle_deg}°", "tribord" if z.sens > 0 else "bâbord",
                    f"{nombre(z.V0_noeuds, 1)} nd", f"{nombre(z.d1, 1)}°", f"{nombre(z.d2, 1)}°"] for z in f.zigzags]
        y = p.tableau(MARGE, y, ["Zig-zag", "1re barre", "V₀", "1er dépassement", "2e dépassement"], rangees,
                      [0.16, 0.14, 0.10, 0.18, 0.18], alignements="llrrr", marques=[f.estime] * len(rangees))
        traces = [z for z in f.zigzags if z.sens > 0]
        place_conditions = 0.022 + sum(hauteur_paragraphe(c, 1 - 2 * MARGE, 6.4) for c in conditions)
        hauteur = max(0.05, (y - 0.042 - place_conditions) / max(1, len(traces)) - 0.05)
        for z in traces:
            ax = p.axes(MARGE + 0.05, y - 0.012, 1 - 2 * MARGE - 0.07, hauteur)
            tracer_zigzag(ax, z)
            y -= hauteur + 0.05
    else:
        y = p.paragraphe(MARGE, y, "non calculé", 1 - 2 * MARGE)
    y = p.titre(y, "Conditions des essais")
    for c in conditions:
        y = p.paragraphe(MARGE, y, c, 1 - 2 * MARGE, 6.4)
    p.verifier(y)
    return p


def page_4(plt, f: Fiche) -> Page:
    p = Page(plt, f, 4, "Livret de manœuvre : petits fonds, squat, vent, notes")
    y = p.haut
    y = p.titre(y, "8. Petits fonds : vitesse et giration à régime constant")
    if f.petits_fonds:
        y = p.paragraphe(MARGE, y, f.conditions_petits_fonds + ".", 1 - 2 * MARGE, 6.8, color=GRIS)
        profond = next((g for g in f.girations if g.vitesse == "manœuvre" and g.sens > 0), None)
        rangees = []
        if profond is not None:
            rangees.append(["eau profonde", "—", f"{nombre(profond.V0_noeuds, 2)} nd", metres(profond.avance),
                            metres(profond.transfert), metres(profond.diametre_tactique), duree(profond.t180)])
        for q in f.petits_fonds:
            g = q.giration
            rangees.append([f"h/T = {nombre(q.h_T, 1)}", f"{nombre(q.h, 1)} m",
                            "—" if q.vitesse_noeuds is None else f"{nombre(q.vitesse_noeuds, 2)} nd",
                            metres(None if g is None else g.avance), metres(None if g is None else g.transfert),
                            metres(None if g is None else g.diametre_tactique), duree(None if g is None else g.t180)])
        y = p.tableau(MARGE, y, ["Fond", "Hauteur d'eau", "Vitesse", "Avance", "Transfert", "Diamètre tactique",
                                 "180°"], rangees, [0.12, 0.10, 0.09, 0.155, 0.155, 0.165, 0.095],
                      marques=[f.estime] * len(rangees))
        hauteur = 0.165
        ax = p.axes(MARGE + 0.05, y - 0.005, 0.40, hauteur)
        if profond is not None:
            ax.plot(profond.y, profond.x, color=COULEURS_HT[math.inf], lw=1.1, label="eau profonde")
        for q in f.petits_fonds:
            if q.giration is not None:
                ax.plot(q.giration.y, q.giration.x, color=COULEURS_HT.get(q.h_T, GRIS), lw=1.1,
                        label=f"h/T = {nombre(q.h_T, 1)}")
        courbes = ([profond] if profond is not None else []) + [q.giration for q in f.petits_fonds if q.giration]
        cadrer(ax, [g.y for g in courbes], [g.x for g in courbes])
        ax.set_xlabel("transfert (m)", fontsize=6.5, color=GRIS)
        ax.set_ylabel("avance (m)", fontsize=6.5, color=GRIS)
        ax.legend(fontsize=6, frameon=False, loc="lower right")
        texte_y = y - 0.005
        x_txt = MARGE + 0.52
        texte_y = p.paragraphe(x_txt, texte_y, "Corrections de petits fonds du simulateur (Kijima et Nakiri, "
                                               "Ankudinov, Amin et Hasegawa, résistance de Lackenby) sous h/T = 4, "
                                               "profondeur uniforme sous les cinq points de carène ; giration barre "
                                               "toute sur tribord depuis la route droite établie à ce fond.",
                               1 - MARGE - x_txt, 6.6, color=GRIS)
        y -= hauteur + 0.045
    else:
        y = p.paragraphe(MARGE, y, "non calculé", 1 - 2 * MARGE)
    y = p.titre(y, "9. Squat (Barrass, tel que calculé par le simulateur), en mètres")
    if f.squat:
        sq = f.squat
        entetes = ["h/T"] + [f"{nombre(v, 0)} nd" for v in sq["vitesses"]]
        rangees = []
        for h_T, ligne, lf in zip(sq["h_T"], sq["valeurs"], sq["Fn_h"]):
            rangees.append([f"{nombre(h_T, 1)} ({nombre(h_T * sq['T'], 1)} m)"]
                           + [nombre(s, 2) + ("†" if fn >= 0.7 else "") for s, fn in zip(ligne, lf)])
        largeur_v = (1 - 2 * MARGE - 0.14 - 0.06) / len(sq["vitesses"])
        y = p.tableau(MARGE, y, entetes, rangees, [0.14] + [largeur_v] * len(sq["vitesses"]),
                      marques=[f.estime] * len(rangees))
        y = p.paragraphe(MARGE, y, f"Squat maximal, {sq['extremite']} (C_b = {nombre(sq['C_b'], 3)}) ; chenal non "
                                   "restreint. † nombre de Froude de profondeur Fn_h ≥ 0,7 (vitesse proche de la "
                                   "vitesse critique : hors du domaine usuel des formules).", 1 - 2 * MARGE, 6.5,
                         color=GRIS)
    else:
        y = p.paragraphe(MARGE, y, "non calculé", 1 - 2 * MARGE)
    y = p.titre(y, "10. Vent")
    y = p.paragraphe(MARGE, y, f.vent, 1 - 2 * MARGE, 6.8)
    y = p.titre(y, "Notes (écarts consignés du banc d'essais, valeurs estimées)")
    for n in f.notes:
        y = p.paragraphe(MARGE, y, "– " + n, 1 - 2 * MARGE, 6.5)
    y = p.titre(y, "Références")
    p.texte(MARGE, y, "Documents utilisés", fontsize=6.5, weight="bold")
    y -= 0.012
    for r in f.references:
        y = p.paragraphe(MARGE, y, "– " + r, 1 - 2 * MARGE, 5.9, interligne=1.25, em=0.56)
    p.texte(MARGE, y, "Documents utiles", fontsize=6.5, weight="bold")
    y -= 0.012
    for r in f.references_utiles:
        y = p.paragraphe(MARGE, y, "– " + r, 1 - 2 * MARGE, 5.9, interligne=1.25, em=0.56)
    p.verifier(y)
    return p


# --- Écriture -------------------------------------------------------------------------------------------------------------
def ecrire(f: Fiche, chemin, apercus=None) -> Resultat:
    """Écrit la fiche en PDF (4 pages A4 portrait) ; `apercus` : dossier des pages en PNG (contrôle)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages

    chemin = Path(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    reglages = {"pdf.fonttype": 42, "font.family": "DejaVu Sans", "axes.unicode_minus": True,
                "axes.formatter.use_locale": False}
    resultat = Resultat(chemin, 0)
    with plt.rc_context(reglages):
        meta = {"Title": f"Fiche de manœuvre — {f.nom}", "Author": "ETDEL",
                "Subject": f"Pytheas {f.version} — {MENTION}", "Creator": f"Pytheas {f.version}",
                "Keywords": "Pytheas, fiche de manœuvre, simulateur"}
        with PdfPages(chemin, metadata=meta) as pdf:
            for k, faire in enumerate((page_1, page_2, page_3, page_4), start=1):
                page = faire(plt, f)
                _virgules(page.fig)
                pdf.savefig(page.fig)
                if apercus is not None:
                    dossier = Path(apercus)
                    dossier.mkdir(parents=True, exist_ok=True)
                    png = dossier / f"{chemin.stem}_page{k}.png"
                    page.fig.savefig(png, dpi=110)
                    resultat.apercus.append(png)
                resultat.textes.append(page.textes)
                resultat.pages += 1
                plt.close(page.fig)
    return resultat


def _virgules(fig) -> None:
    """Graduations des axes à la française (virgule décimale, espace des milliers)."""
    from matplotlib.ticker import FuncFormatter

    def format_(x, _):
        if abs(x - round(x)) < 1e-9:
            return f"{x:,.0f}".replace(",", " ").replace("-", "−")
        return f"{x:g}".replace(".", ",").replace("-", "−")

    for ax in fig.axes:
        if ax.axison:
            ax.xaxis.set_major_formatter(FuncFormatter(format_))
            ax.yaxis.set_major_formatter(FuncFormatter(format_))
