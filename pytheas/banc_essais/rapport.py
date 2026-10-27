# ETDEL © 2026 — banc d'essais : tableau de conformité, rapport texte et graphiques (matplotlib, facultatif)
"""Mise en forme des résultats d'une campagne : tableau de conformité, rapport Markdown, graphiques.

Le rapport complet (J2) enrichira cette mise en forme ; en J1 : tableau de conformité aux valeurs publiées et aux
critères OMI, point d'autopropulsion, coût d'un pas, graphiques des trajectoires et des séries, références.
matplotlib n'est importé que pour tracer (extra « banc » de pyproject.toml).
"""

from __future__ import annotations

import datetime as _dt
import math
from pathlib import Path

from pytheas.banc_essais import references
from pytheas.banc_essais.campagne import Campagne, Ligne

REFERENCES_UTILISEES = (
    "Yasukawa H., Yoshimura Y. (2015). Introduction of MMG standard method for ship maneuvering predictions. "
    "J Mar Sci Technol 20:37–52, tableaux 4 à 7 (valeurs calculées). "
    "https://link.springer.com/content/pdf/10.1007/s00773-014-0293-y.pdf",
    "OMI — Résolution MSC.137(76), Standards for ship manoeuvrability (2002) : définitions (avance, diamètre "
    "tactique, giration initiale, dépassements) et critères.",
    "OMI — MSC/Circ.1053, Explanatory notes to the standards for ship manoeuvrability (2002).",
    "Cahier des charges Pytheas : § 4.7 (conventions), § 4.8 (déterminisme), § 5.13 (banc d'essais), § 5.14 "
    "(performances), annexe A (données KVLCC2).",
)
REFERENCES_UTILES = (
    "SIMMAN 2008 / 2014 — Workshop on Verification and Validation of Ship Manoeuvring Simulation Methods "
    "(KVLCC2, essais libres).",
    "ITTC — Recommended Procedures 7.5-04-02-01, Full Scale Manoeuvring Trials.",
    "OMI — Résolution A.601(15), Provision and display of manoeuvring information on board ships.",
    "Fossen T. I. (2011). Handbook of Marine Craft Hydrodynamics and Motion Control. Wiley.",
)

SENS = {+1: "tribord (+)", -1: "bâbord (−)"}


def _nombre(x: float | None, decimales: int = 2) -> str:
    """Nombre au format français (virgule décimale) ; tiret si absent."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "—"
    return f"{x:.{decimales}f}".replace(".", ",").replace("-", "−")


def _verdict(v: bool | None) -> str:
    return "—" if v is None else ("conforme" if v else "NON CONFORME")


def _ecart(ligne: Ligne) -> str:
    if ligne.cible is None or ligne.cible.ecart is None:
        return "—"
    if ligne.cible.angle:
        return f"{_nombre(ligne.cible.ecart, 1)}° (±{_nombre(ligne.cible.tolerance, 0)}°)"
    return f"{_nombre(100.0 * ligne.cible.ecart, 1)} % (±{_nombre(100.0 * ligne.cible.tolerance, 0)} %)"


def lignes_tableau(c: Campagne) -> list[list[str]]:
    entete = ["Grandeur", "1re barre", "Calculé", "Publié", "Écart (tolérance)", "Annexe A",
              "Critère OMI", "OMI"]
    lignes = [entete]
    for ligne in c.lignes:
        angle = references.EST_UN_ANGLE[ligne.grandeur]
        d = 1 if angle else 2
        lignes.append([
            references.LIBELLES[ligne.grandeur], SENS[ligne.sens], _nombre(ligne.valeur, d),
            "—" if ligne.cible is None else _nombre(ligne.cible.reference, d), _ecart(ligne),
            "—" if ligne.cible is None else _verdict(ligne.cible.conforme),
            "—" if ligne.critere_omi is None else "≤ " + _nombre(ligne.critere_omi, d),
            _verdict(ligne.conforme_omi),
        ])
    return lignes


def tableau_texte(c: Campagne) -> str:
    """Tableau de conformité en colonnes alignées (console)."""
    lignes = lignes_tableau(c)
    largeurs = [max(len(l[i]) for l in lignes) for i in range(len(lignes[0]))]
    sortie = []
    for k, l in enumerate(lignes):
        sortie.append("  ".join(cellule.ljust(largeurs[i]) for i, cellule in enumerate(l)).rstrip())
        if k == 0:
            sortie.append("  ".join("-" * w for w in largeurs))
    return "\n".join(sortie)


def resume_texte(c: Campagne) -> str:
    """Conditions d'essai, point d'autopropulsion, tableau, essais libres, coût d'un pas."""
    lignes = [
        f"Navire : {c.navire} — Lpp = {_nombre(c.Lpp, 2)} m — U₀ = {_nombre(c.U0, 4)} m/s "
        f"({_nombre(c.U0 / (1852 / 3600), 2)} nœuds) — L/V = {_nombre(c.L_sur_V, 2)} s — pas = {c.dt * 1000:g} ms "
        f"— ρ = {_nombre(c.masse_volumique, 0)} kg/m³ (navire et environnement)",
    ]
    if c.desactives:
        lignes.append(f"Modèle comparé sans les modules {', '.join(c.desactives)} (absents du modèle des valeurs "
                      f"calculées publiées) ; coût d'un pas mesuré sur le modèle complet.")
    if c.point is not None:
        p = c.point
        lignes.append(f"Point d'autopropulsion : n = {_nombre(p.regime, 6)} tr/s ({_nombre(60 * p.regime, 3)} tr/min) ; "
                      f"résidus u̇ = {p.u_point:.2e} m/s², v̇ = {p.v_point:.2e} m/s², ṙ = {p.r_point:.2e} rad/s² "
                      f"({p.iterations} évaluations)")
    for sens, ind in c.indices.items():
        lignes.append(f"Giration {SENS[sens]} : transfert à 90° = {_nombre(_div(ind.transfert, c.Lpp), 3)} Lpp ; "
                      f"cap 90° à t = {_nombre(ind.temps_90, 1)} s ; cap 180° à t = {_nombre(ind.temps_180, 1)} s")
    if not c.omi_applicable:
        lignes.append(f"Critères OMI non applicables : Lpp = {_nombre(c.Lpp, 2)} m < "
                      f"{_nombre(references.LONGUEUR_MIN_OMI, 0)} m (maquette).")
    lignes.append("")
    lignes.append(tableau_texte(c))
    libres = [l for l in c.lignes if l.essai_libre is not None]
    if libres:
        lignes.append("")
        lignes.append("Essais libres de maquette (information, écart consigné sans correction) :")
        for l in libres:
            ecart = None if l.valeur is None else l.valeur - l.essai_libre
            lignes.append(f"  {references.LIBELLES[l.grandeur]}, {SENS[l.sens]} : essai libre "
                          f"{_nombre(l.essai_libre, 1)}°, calculé {_nombre(l.valeur, 1)}°, écart {_nombre(ecart, 1)}°")
    for remarque in references.REMARQUES.get(c.navire, ()):
        lignes.append("")
        lignes.append(f"Remarque : {remarque}")
    if c.cout is not None:
        k = c.cout
        lignes.append("")
        lignes.append(f"Coût d'un pas complet (4 évaluations RK4 + mise à jour discrète) : "
                      f"{_nombre(k.pas_s * 1e6, 1)} µs ; une évaluation : {_nombre(k.evaluation_s * 1e6, 1)} µs ; "
                      f"accélération possible pour un navire : ×{_nombre(k.acceleration_possible, 0)} "
                      f"(médiane de séries de {k.nombre_pas} pas)")
    return "\n".join(lignes)


def _div(x: float | None, y: float) -> float | None:
    return None if x is None else x / y


def rapport_markdown(campagnes: list[Campagne], images: dict[str, list[Path]] | None = None) -> str:
    """Rapport J1 en Markdown : une section par navire, puis la liste des références."""
    images = images or {}
    date = _dt.date.today().isoformat()
    md = ["<!-- ETDEL © 2026 — rapport du banc d'essais (généré par python -m pytheas.banc_essais) -->", "",
          "# Banc d'essais Pytheas — giration et zig-zag (jalon J1)", "",
          f"Généré le {date}. Conditions : eau profonde, calme, route droite établie à U₀, régime d'hélice constant "
          "fixé au point d'autopropulsion, ordre de barre à t = 0. Grandeurs au milieu du navire (définitions OMI "
          "MSC.137(76)) ; pour l'avance et le diamètre tactique, tout point de l'axe longitudinal donne la même valeur, "
          "puisque le navire est alors en travers puis à contre-route. Les écarts sont consignés, jamais corrigés.", ""]
    for c in campagnes:
        md += [f"## {c.navire}", "", "```", resume_texte(c), "```", ""]
        for chemin in images.get(c.navire, []):
            md += [f"![{chemin.stem}]({chemin.name})", ""]
    md += ["## Références", "", "### Documents utilisés"]
    md += [f"- {r}" for r in REFERENCES_UTILISEES]
    md += ["", "### Documents utiles"]
    md += [f"- {r}" for r in REFERENCES_UTILES]
    return "\n".join(md) + "\n"


# --- Graphiques -----------------------------------------------------------------------------------
# Couleurs : palette catégorielle de référence (deux premières teintes), encre et fond neutres.
COULEURS = {+1: "#2a78d6", -1: "#eb6834"}
ENCRE, ENCRE_2, GRILLE, FOND = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"


def tracer(c: Campagne, dossier: Path) -> list[Path]:
    """Trajectoires de giration et séries des zig-zag, en PNG dans `dossier`. Renvoie les chemins écrits."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    dossier.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"axes.edgecolor": ENCRE_2, "axes.labelcolor": ENCRE, "xtick.color": ENCRE_2,
                         "ytick.color": ENCRE_2, "text.color": ENCRE, "axes.facecolor": FOND,
                         "figure.facecolor": FOND, "axes.grid": True, "grid.color": GRILLE,
                         "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False})
    chemins: list[Path] = []

    if c.girations:
        fig, ax = plt.subplots(figsize=(8, 5.5))
        for sens, rec in c.girations.items():
            ind = c.indices[sens]
            ax.plot(rec.e / c.Lpp, rec.n / c.Lpp, color=COULEURS[sens], linewidth=1.6,
                    label=f"δ = {sens * 35:+d}°".replace("-", "−") + f" : A′ = {_nombre(_div(ind.avance, c.Lpp))}, "
                          f"D′_T = {_nombre(_div(ind.diametre_tactique, c.Lpp))}")
        ax.set_aspect("equal")
        ax.set_xlabel("Est / Lpp (milieu du navire)")
        ax.set_ylabel("Nord / Lpp (route initiale au Nord)")
        ax.set_title(f"{c.navire} — giration 35°", loc="left")
        ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncols=1)
        chemin = dossier / f"{c.navire}_giration.png"
        fig.savefig(chemin, dpi=130, bbox_inches="tight")
        plt.close(fig)
        chemins.append(chemin)

    for barre_deg in (10, 20):
        cles = [(b, s) for (b, s) in c.zigzags if b == barre_deg]
        if not cles:
            continue
        fig, axes = plt.subplots(len(cles), 1, figsize=(8, 3.2 * len(cles)), sharex=True, squeeze=False)
        for ax, cle in zip(axes[:, 0], cles):
            rec, sens = c.zigzags[cle], cle[1]
            t_adim = rec.t * c.U0 / c.Lpp
            ax.plot(t_adim, [math.degrees(x - rec.psi[0]) for x in rec.psi], color=COULEURS[sens],
                    linewidth=1.6, label="écart de cap ψ − ψ₀")
            reelle = rec.barre_reelle
            serie_barre = reelle if not all(math.isnan(x) for x in reelle) else rec.barre_ordonnee
            ax.plot(t_adim, [math.degrees(x) for x in serie_barre], color=ENCRE_2, linewidth=1.0,
                    linestyle="--", label="barre réelle δ" if serie_barre is reelle else "barre ordonnée δ")
            dep = c.depassements[cle]
            ax.set_ylabel("degrés")
            ax.set_title(f"{c.navire} — zig-zag {sens * barre_deg:+d}/{sens * barre_deg:+d} : "
                         f"1er dépassement {_nombre(_deg(dep.depassement_1), 1)}°, "
                         f"2e {_nombre(_deg(dep.depassement_2), 1)}°", loc="left", fontsize=10)
            ax.legend(frameon=False, loc="upper right", fontsize=8)
        axes[-1, 0].set_xlabel("t′ = t·U₀/Lpp")
        chemin = dossier / f"{c.navire}_zigzag_{barre_deg}.png"
        fig.tight_layout()
        fig.savefig(chemin, dpi=130)
        plt.close(fig)
        chemins.append(chemin)
    return chemins


def _deg(x: float | None) -> float | None:
    return None if x is None else math.degrees(x)
