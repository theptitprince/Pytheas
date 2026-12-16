# ETDEL © 2026 — banc d'essais : rapport complet (jalon J2), tous navires et tous essais en une commande
"""Rapport complet du banc d'essais : pour chaque navire de la bibliothèque, les essais J1 (campagne : point
d'autopropulsion, giration, zig-zag, essais bi-hélice et à pas variable, coût d'un pas), les essais J4 pertinents
(`essais_j4` : arrêts, marche arrière, machines, air de lancement, modes du pas variable, évitage, coque de basse
vitesse), les essais J3 du roulis en 4DDL (`essais_j3` : extinction, gîte en giration et sous le vent ; groupe
« roulis ») et les essais J5 des petits fonds (`essais_j5` : giration et zig-zag du KVLCC2 en petits fonds, squat de
Barrass, passage en chenal dragué ; groupe « petits_fonds ») et les spirales directe et inverse des navires joués
(`spirale`, groupe « spirale ») et le banc du pilote automatique (`essais_pilote`, groupe « pilote »), puis un
rapport Markdown unique : synthèse, et par navire et par essai, trajectoires et séries (images),
tableau de conformité (mesuré, référence, tolérance, verdict) et liste des références (règle 12).

    python -m pytheas.banc_essais --complet --rapport --tracer --sortie enregistrements/rapports/banc

Verdicts : « conforme » ; « NON CONFORME » ; « écart consigné » (hors tolérance, à la valeur consignée au § 5.13 et
dans sa bande : `references.ECARTS_CONSIGNES`, sans retouche de coefficient) ; « relevé » (grandeur relevée sans
critère).
"""

from __future__ import annotations

import datetime as _dt
import time
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from pytheas.banc_essais import campagne as cp
from pytheas.banc_essais import essais_j3, essais_j4, essais_j5, essais_pilote, rapport, references, spirale
from pytheas.banc_essais.essais_j4 import Mesure, ResultatEssai, Trace
from pytheas.commun import bibliotheque
from pytheas.commun.bibliotheque import chemin_navire

STATUTS = ("conforme", "écart consigné", "NON CONFORME", "relevé")

REFERENCES_J4 = (
    "OMI — MSC/Circ.1053, Explanatory notes to the standards for ship manoeuvrability, appendice 3 (course d'arrêt "
    "S/L = A·ln(1 + B) + C).",
    "Okuda R., Suzuki T., Yasukawa H., Sano M., Hirata N., Matsuda A. (2019). Effect of propeller rotation direction "
    "on maneuverability of a twin-propeller and twin-rudder ship. Conf. Proc. JASNAOE 28:511-516, Tableau 6 et Fig. 6 "
    "(arrêt en crash). https://doi.org/10.14856/conf.28.0_511",
    "Wang J., Sun C., Wan D. (2018). CFD simulations of ship stopping maneuver with reversing propeller. Conf. Proc. "
    "JASNAOE 27:27-30 (essai libre d'arrêt de la maquette du KVLCC2). "
    "https://www.jstage.jst.go.jp/article/conf/27/0/27_27/_article/-char/ja/",
    "Yoshimura Y., Nakao I., Ishibashi A. (2009). Unified mathematical model for ocean and harbour manoeuvring. "
    "MARSIM 2009, éq. 1 à 21. https://eprints.lib.hokudai.ac.jp/repo/huscap/all/42969/MARSIM09(Yoshimura)auther.pdf",
    "Mournianakis K. (2015). Modeling and simulation of the starting procedure of a large two-stroke marine diesel "
    "engine. Thèse de diplôme, NTUA, § 6 et 7. "
    "https://dspace.lib.ntua.gr/xmlui/bitstream/handle/123456789/42256/Mournianakis_Diploma_Thesis.pdf",
    "IACS UR M61 Rev.3 (février 2024), Starting arrangements of internal combustion engines, § M61.1.3 à M61.1.5. "
    "https://www.classnk.or.jp/hp/pdf/info_service/iacs_ur_and_ui/ur_m61_rev.3_feb_2024ul.pdf",
    "IACS, Requirements concerning machinery installations (UR M3 Rev.5, M25 Rev.3). "
    "https://maritimeexpert.wordpress.com/wp-content/uploads/2016/08/machinary.pdf",
    "MAN Diesel & Turbo (2014). MAN B&W S80MC-C8.2-TII Project Guide, § 6.03 et 16.01 (fig. 16.01.08a). "
    "https://www.everllence.com/applications/projectguides/2stroke/content/printed/replaced/S80MC-C8_2.pdf",
    "Caterpillar Motoren / MaK (2008). Project Guide VM 43 C Propulsion, § 4. "
    "https://pdfcoffee.com/project-guide-mak-vm-43-c-propulsion-pdf-free.html",
    "Wärtsilä (2020). Wärtsilä 46F Product Guide, § 2.2. "
    "https://brandhub.wartsila.com/m/39438d6bb2d10bd3/original/Wartsila-46F-Product-guide.pdf",
)
REFERENCES_J4_UTILES = (
    "Smogeli Ø.N. (2006). Control of Marine Propellers: from Normal to Extreme Conditions. Thèse, NTNU (hélice en "
    "quatre quadrants). https://hdl.handle.net/11250/237615",
    "Kitagawa Y., Tsukada Y. (2024). An experimental study for constructing a simple prediction method of a ship's "
    "hydrodynamic characteristics in a propeller reverse operation. Conf. Proc. JASNAOE 38:413-420.",
    "Tanaka S., Hori S. (2015). Model test and CFD analysis of maneuvering forces on a ship under reverse rotations of "
    "propeller. Conf. Proc. JASNAOE 21:511-514.",
    "Yabuki H., Sasaki N., Yoshimura Y. (1999). Stopping ability of a ship with single CPP and single rudder. J. Japan "
    "Inst. Navigation 101:95-102.",
)


# --- Structure du rapport --------------------------------------------------------------------------------------------
@dataclass
class BlocNavire:
    navire: str
    campagnes: list[cp.Campagne] = field(default_factory=list)
    resultats: list[ResultatEssai] = field(default_factory=list)
    images: dict[str, list[Path]] = field(default_factory=dict)     # clé de campagne ou d'essai → images
    erreurs: list[str] = field(default_factory=list)                 # essais J1 impossibles
    duree_s: float = 0.0

    def mesures(self) -> list[Mesure]:
        sortie = [m for c in self.campagnes for m in mesures_campagne(c)]
        for r in self.resultats:
            sortie += r.mesures
            if r.erreur is not None:
                sortie.append(Mesure("essai non obtenu", r.erreur, verdict=False, essai=r.cle))
        sortie += [Mesure("essais J1 impossibles", e, verdict=False, essai="J1") for e in self.erreurs]
        return sortie

    def decompte(self) -> Counter:
        return Counter(_statut_court(m) for m in self.mesures())


def _statut_court(m: Mesure) -> str:
    s = m.statut
    return "conforme" if s.startswith("conforme") else s


def lister_navires() -> list[str]:
    """Navires de la bibliothèque (dossiers qui contiennent un navire.toml), par ordre alphabétique."""
    return bibliotheque.lister_navires()


def mesures_campagne(c: cp.Campagne) -> list[Mesure]:
    """Tableau de conformité d'une campagne J1 en mesures : valeurs calculées publiées, critères OMI, critères
    chiffrés des essais de plausibilité (E1, E2, E8 du Côte d'Opale)."""
    sortie: list[Mesure] = []
    for ligne in c.lignes:
        angle = references.EST_UN_ANGLE[ligne.grandeur]
        d, unite = (1, "°") if angle else (2, " Lpp")
        libelle = f"{references.LIBELLES[ligne.grandeur]}, 1re barre {rapport.SENS[ligne.sens]}"
        valeur = rapport._nombre(ligne.valeur, d) + ("" if ligne.valeur is None else unite)
        if ligne.cible is not None:
            v = ligne.cible
            tol = (f"±{rapport._nombre(v.tolerance, 0)}°" if v.angle
                   else f"±{rapport._nombre(100 * v.tolerance, 0)} %")
            ecart = rapport._ecart(ligne).split(" (")[0]
            sortie.append(Mesure(f"{libelle} (écart {ecart})", valeur, rapport._nombre(v.reference, d) + unite, tol,
                                 v.conforme if v.conforme is not None else False,
                                 ((c.cle, ligne.grandeur, ligne.sens), ligne.valeur), "valeur publiée"))
        if ligne.critere_omi is not None:
            sortie.append(Mesure(libelle, valeur, "≤ " + rapport._nombre(ligne.critere_omi, d) + unite, "critère",
                                 ligne.conforme_omi if ligne.conforme_omi is not None else False,
                                 essai="OMI MSC.137(76)"))
        if ligne.cible is None and ligne.critere_omi is None:
            sortie.append(Mesure(libelle, valeur, essai="relevé"))
    for essai, verdict, detail in cp.criteres_plausibilite(c):
        sortie.append(Mesure(detail, "voir détail", "contrat 0.6.0 § 3", "—",
                             False if verdict is None else verdict, essai=essai))
    return sortie


# --- Exécution -------------------------------------------------------------------------------------------------------
def executer_complet(navires: list[str], essais: list[str], dt: float, cap_giration: float, sortie: Path,
                     tracer: bool = False, journal=print) -> list[BlocNavire]:
    """Passe les essais J1 et J4 retenus sur chaque navire, avec la progression dans `journal`."""
    essais_j1 = [e for e in cp.ESSAIS if e in essais]
    plan: list[tuple[str, object]] = []          # (navire, variante J1 ou définition J4)
    for navire in navires:
        if essais_j1:
            for variante in references.VARIANTES.get(navire, {None: None}):
                plan.append((navire, ("J1", variante)))
        plan += [(navire, d) for d in essais_j4.definitions(navire, essais)]
        plan += [(navire, d) for d in essais_j3.definitions(navire, essais)]
        plan += [(navire, d) for d in essais_j5.definitions(navire, essais)]
        plan += [(navire, d) for d in spirale.definitions(navire, essais)]
        plan += [(navire, d) for d in essais_pilote.definitions(navire, essais)]
    total, debut = len(plan), time.perf_counter()
    blocs: dict[str, BlocNavire] = {n: BlocNavire(n) for n in navires}
    j1_impossible: set[str] = set()
    for k, (navire, tache) in enumerate(plan, start=1):
        bloc = blocs[navire]
        t0 = time.perf_counter()
        if isinstance(tache, tuple):
            variante = tache[1]
            nom = "essais J1" + ("" if variante is None else f" ({variante})")
            journal(f"[{k}/{total}] {navire} — {nom}…")
            if navire in j1_impossible:
                continue
            try:
                c = cp.executer(navire, essais_j1, dt, cap_giration, variante=variante,
                                journal=lambda texte: journal("    " + texte))
            except (cp.ModelesAbsents, bibliotheque.ErreurBibliotheque) as erreur:   # 0.24.0 : dossier posé à la main
                bloc.erreurs.append(str(erreur))
                j1_impossible.add(navire)
                continue
            bloc.campagnes.append(c)
            if tracer:
                bloc.images[c.cle] = rapport.tracer(c, sortie)
        else:
            journal(f"[{k}/{total}] {navire} — {tache.cle} {tache.titre}…")
            r = essais_j4.executer(tache)
            bloc.resultats.append(r)
            if tracer and r.erreur is None:
                bloc.images[_cle_resultat(r, len(bloc.resultats))] = [
                    tracer_trace(t, sortie / f"{navire}_{t.suffixe}.png", navire) for t in r.traces]
        duree = time.perf_counter() - t0
        bloc.duree_s += duree
        journal(f"    fait en {duree:.1f} s (écoulé {_hms(time.perf_counter() - debut)})")
    return [blocs[n] for n in navires]


def _cle_resultat(r: ResultatEssai, indice: int) -> str:
    return f"{r.navire}#{indice}"


def _hms(s: float) -> str:
    m, s = divmod(int(round(s)), 60)
    h, m = divmod(m, 60)
    return f"{h} h {m:02d} min {s:02d} s" if h else f"{m} min {s:02d} s"


# --- Graphiques des essais J4 ----------------------------------------------------------------------------------------
def tracer_trace(trace: Trace, chemin: Path, navire: str) -> Path:
    """Manœuvre : trajectoire, vitesses et régimes (`arriere.tracer_serie`) ; machine : régimes, pression d'air et pas ;
    roulis (J3) : gîte, vitesse de roulis et de lacet, vitesse."""
    chemin.parent.mkdir(parents=True, exist_ok=True)
    Lpp = essais_j4.dimensions(navire)[0]
    if trace.genre == "manoeuvre":
        essais_j4.ar.tracer_serie(trace.serie, chemin, trace.titre, Lpp)
        return chemin
    if trace.genre == "roulis":
        tracer_roulis(trace, chemin)
        return chemin
    if trace.genre == spirale.GROUPE:
        spirale.tracer(trace, chemin)
        return chemin
    if trace.genre == essais_pilote.GROUPE:
        essais_pilote.tracer(trace, chemin)
        return chemin
    if trace.genre == "petits_fonds":
        tracer_petits_fonds(trace, chemin, Lpp)
        return chemin
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    serie, rec = trace.serie, trace.serie.rec
    pression = np.asarray(serie.pression, dtype=float)
    pas = [nom for nom in rec.variables if nom.startswith("pas_")]
    prog = "charge_admise_0" in rec.variables and len(serie.limiteur) == len(rec.t)   # E4-18 : enveloppe et puissance
    panneaux = 1 + int(np.any(np.isfinite(pression))) + int(bool(pas)) + int(prog)
    fig, axes = plt.subplots(panneaux, 1, figsize=(10, 2.8 * panneaux), sharex=True, squeeze=False)
    ax = axes[0, 0]
    for i in range(serie.n_P.shape[1]):
        ax.plot(rec.t, serie.n_P[:, i] / essais_j4.TR_MIN, linewidth=1.4, label=f"régime réel, hélice {i}")
    ax.set_ylabel("tr/min")
    ax.grid(True)
    ax.legend(frameon=False, fontsize=8)
    ax.set_title(trace.titre, loc="left", fontsize=10)
    j = 1
    if np.any(np.isfinite(pression)):
        axes[j, 0].plot(rec.t, pression / essais_j4.ar.BAR, color="#eb6834", linewidth=1.4, label="air de lancement")
        axes[j, 0].set_ylabel("bar")
        axes[j, 0].grid(True)
        axes[j, 0].legend(frameon=False, fontsize=8)
        j += 1
    if pas:
        for nom in pas:
            axes[j, 0].plot(rec.t, rec.actionneur(nom), linewidth=1.4, label=f"{nom} (fraction de P_D_max)")
        axes[j, 0].set_ylabel("pas")
        axes[j, 0].grid(True)
        axes[j, 0].legend(frameon=False, fontsize=8)
        j += 1
    if prog:
        pmax = float(essais_j4.donnees(navire)["machine"]["puissance_max_kW"]) * 1e3
        axes[j, 0].plot(rec.t, [abs(x[0]["puissance"]) / pmax for x in serie.limiteur], linewidth=1.4, label="puissance réelle")
        axes[j, 0].plot(rec.t, rec.actionneur("charge_admise_0"), linewidth=1.2, label="charge_admise_0 (enveloppe)")
        axes[j, 0].set_ylabel("fraction de P max")
        axes[j, 0].grid(True)
        axes[j, 0].legend(frameon=False, fontsize=8)
    axes[-1, 0].set_xlabel("t (s)")
    fig.tight_layout()
    fig.savefig(chemin, dpi=110)
    plt.close(fig)
    return chemin


def tracer_roulis(trace: Trace, chemin: Path) -> None:
    """Essai J3 : gîte φ (°, > 0 sur tribord), vitesses de roulis p et de lacet r (°/s), vitesse fond (nœuds)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    rec = trace.serie.rec
    fig, axes = plt.subplots(3, 1, figsize=(10, 7.5), sharex=True)
    axes[0].plot(rec.t, np.degrees(rec.eta[:, 3]), linewidth=1.4, color="#2a6fdb")
    axes[0].axhline(0.0, color="#888888", linewidth=0.8)
    axes[0].set_ylabel("gîte φ (°, > 0 Td)")
    axes[0].set_title(trace.titre, loc="left", fontsize=10)
    axes[1].plot(rec.t, np.degrees(rec.nu[:, 3]), linewidth=1.2, label="p (°/s)")
    axes[1].plot(rec.t, np.degrees(rec.nu[:, 5]), linewidth=1.2, label="r (°/s)")
    axes[1].legend(frameon=False, fontsize=8)
    axes[2].plot(rec.t, np.hypot(rec.nu[:, 0], rec.nu[:, 1]) * 3600.0 / 1852.0, linewidth=1.2, color="#eb6834")
    axes[2].set_ylabel("vitesse fond (nœuds)")
    axes[2].set_xlabel("t (s)")
    for ax in axes:
        ax.grid(True)
    fig.tight_layout()
    fig.savefig(chemin, dpi=110)
    plt.close(fig)


def tracer_petits_fonds(trace: Trace, chemin: Path, Lpp: float) -> None:
    """Essai J5 (enregistrement du banc J1, `manoeuvres.Enregistrement`) : trajectoire en Lpp, cap et barre."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    rec = trace.serie
    fig, (ax_t, ax_c) = plt.subplots(1, 2, figsize=(12, 5))
    ax_t.plot(rec.e / Lpp, rec.n / Lpp, linewidth=1.4, color="#2a6fdb")
    ax_t.set_aspect("equal")
    ax_t.set_xlabel("e / Lpp")
    ax_t.set_ylabel("n / Lpp")
    ax_t.set_title(trace.titre, loc="left", fontsize=10)
    ax_c.plot(rec.t, np.degrees(rec.psi - rec.psi[0]), linewidth=1.2, label="écart de cap (°)")
    ax_c.plot(rec.t, np.degrees(rec.barre_reelle), linewidth=1.0, label="barre réelle (°)")
    ax_c.set_xlabel("t (s)")
    ax_c.legend(frameon=False, fontsize=8)
    for ax in (ax_t, ax_c):
        ax.grid(True)
    fig.tight_layout()
    fig.savefig(chemin, dpi=110)
    plt.close(fig)


# --- Markdown --------------------------------------------------------------------------------------------------------
def _cellule(texte: str) -> str:
    return str(texte).replace("|", "\\|").replace("\n", " ")


def tableau_mesures(mesures: list[Mesure], colonne_essai: bool = True) -> list[str]:
    entete = (["Essai"] if colonne_essai else []) + ["Grandeur", "Mesuré", "Référence", "Tolérance", "Verdict"]
    lignes = ["| " + " | ".join(entete) + " |", "|" + "---|" * len(entete)]
    for m in mesures:
        statut = f"**{m.statut}**" if m.statut in ("NON CONFORME", "écart consigné") else m.statut
        cellules = ([m.essai] if colonne_essai else []) + [m.grandeur, m.valeur, m.reference, m.tolerance, statut]
        lignes.append("| " + " | ".join(_cellule(c) for c in cellules) + " |")
    return lignes


def _consigne(m: Mesure) -> str:
    """Rappel de l'écart consigné d'une mesure (valeur et bande de `references.ECARTS_CONSIGNES`), s'il y en a un."""
    e = references.ECARTS_CONSIGNES.get(m.consigne[0]) if m.consigne else None
    return "" if e is None else f" ; écart consigné : {e.source}, bande ±" + f"{e.bande:g}".replace(".", ",")


def synthese(blocs: list[BlocNavire]) -> list[list[str]]:
    """Lignes du tableau de synthèse : navire, essais, mesures, puis un décompte par statut et la durée."""
    lignes = [["Navire", "Essais", "Mesures", "Conformes", "Écarts consignés", "NON CONFORMES", "Relevés", "Durée"]]
    total = Counter()
    for b in blocs:
        d = b.decompte()
        total.update(d)
        essais = len(b.campagnes) + len(b.resultats)
        lignes.append([b.navire, str(essais), str(sum(d.values())), str(d["conforme"]), str(d["écart consigné"]),
                       str(d["NON CONFORME"]), str(d["relevé"]), _hms(b.duree_s)])
    lignes.append(["**Total**", str(sum(len(b.campagnes) + len(b.resultats) for b in blocs)),
                   str(sum(total.values())), str(total["conforme"]), str(total["écart consigné"]),
                   str(total["NON CONFORME"]), str(total["relevé"]), _hms(sum(b.duree_s for b in blocs))])
    return lignes


def tout_conforme(blocs: list[BlocNavire]) -> bool:
    """Vrai si aucune mesure n'est NON CONFORME (les écarts consignés ne comptent pas)."""
    return all(b.decompte()["NON CONFORME"] == 0 for b in blocs)


def rapport_markdown(blocs: list[BlocNavire], commande: str = "", duree_s: float | None = None) -> str:
    from pytheas import __version__
    md = ["<!-- ETDEL © 2026 — rapport complet du banc d'essais (généré par python -m pytheas.banc_essais "
          "--complet) -->", "", "# Banc d'essais Pytheas — rapport complet", "",
          f"Pytheas {__version__}, généré le {_dt.date.today().isoformat()}"
          + ("" if duree_s is None else f" en {_hms(duree_s)}") + "."
          + (f" Commande : `{commande}`." if commande else ""), "",
          "Essais J1 : eau profonde, calme, route droite établie à U₀, régime d'hélice constant au point "
          "d'autopropulsion, ordre de barre à t = 0 ; grandeurs au milieu du navire (MSC.137(76)). Essais J4 : machine "
          "du navire ou régime imposé selon l'essai (voir chaque section). Essais J1 et J4 en 3DDL (valeurs publiées "
          "en 3DDL) ; essais J3 (E3-1 à E3-3) en 4DDL, roulis couplé ; essais J5 (E5-1 à E5-5) en petits fonds, "
          "3DDL. Verdicts : « conforme », « NON CONFORME », "
          "« écart consigné » (hors tolérance, à la valeur consignée au § 5.13 et dans sa bande, sans retouche de "
          "coefficient), « relevé » (sans critère). Les écarts sont consignés, jamais corrigés.", "",
          "## Synthèse", ""]
    lignes = synthese(blocs)
    md.append("| " + " | ".join(lignes[0]) + " |")
    md.append("|" + "---|" * len(lignes[0]))
    md += ["| " + " | ".join(l) + " |" for l in lignes[1:]]
    for titre, statut in (("Écarts consignés", "écart consigné"), ("Non-conformités", "NON CONFORME")):
        liste = [(b.navire, m) for b in blocs for m in b.mesures() if m.statut == statut]
        md += ["", f"### {titre} ({len(liste)})", ""]
        md += [f"- {n} — {m.essai} — {m.grandeur} : {m.valeur} (référence {m.reference}, {m.tolerance})"
               + _consigne(m) for n, m in liste] or ["Aucun."]
    for b in blocs:
        md += ["", f"## {b.navire}", ""]
        for e in b.erreurs:
            md += [f"Essais J1 impossibles : {e}", ""]
        for c in b.campagnes:
            md += [f"### Essais J1 — {c.cle}", "", "```", rapport.resume_texte(c), "```", ""]
            mesures = mesures_campagne(c)
            md += (tableau_mesures(mesures) + [""]) if mesures else []
            md += [f"![{p.stem}]({p.name})" for p in b.images.get(c.cle, [])]
        for i, r in enumerate(b.resultats, start=1):
            md += ["", f"### {r.cle} — {r.titre}", "",
                   f"Source : {r.source}. Durée de calcul : {rapport._nombre(r.duree_s, 1)} s.", ""]
            if r.erreur is not None:
                md += [f"**Essai non obtenu** : {r.erreur}", ""]
            md += (tableau_mesures(r.mesures, colonne_essai=False) + [""]) if r.mesures else []
            md += [f"![{p.stem}]({p.name})" for p in b.images.get(_cle_resultat(r, i), [])]
    navires = {b.navire for b in blocs}
    ferry = any(n.startswith("ferry_hiroshima") for n in navires)
    cote_d_opale = "ferry_cote_d_opale" in navires
    j4 = any(not r.cle.startswith(("E3", "E5", "spirale", "pilote")) for b in blocs for r in b.resultats)
    spirales = any(r.groupe == spirale.GROUPE for b in blocs for r in b.resultats)
    pilote = any(r.groupe == essais_pilote.GROUPE for b in blocs for r in b.resultats)
    j3 = any(r.cle.startswith("E3") for b in blocs for r in b.resultats)
    j5 = any(r.cle.startswith("E5") for b in blocs for r in b.resultats)
    utilises = (rapport.REFERENCES_UTILISEES + (rapport.REFERENCES_FERRY if ferry else ())
                + (rapport.REFERENCES_COTE_D_OPALE if cote_d_opale else ()) + (REFERENCES_J4 if j4 else ())
                + (essais_j3.REFERENCES_J3 if j3 else ()) + (essais_j5.REFERENCES_J5 if j5 else ())
                + (spirale.REFERENCES if spirales else ()) + (essais_pilote.REFERENCES if pilote else ()))
    utiles = (rapport.REFERENCES_UTILES + (rapport.REFERENCES_FERRY_UTILES if ferry else ())
              + (rapport.REFERENCES_COTE_D_OPALE_UTILES if cote_d_opale else ()) + (REFERENCES_J4_UTILES if j4 else ())
              + (essais_j3.REFERENCES_J3_UTILES if j3 else ()) + (essais_j5.REFERENCES_J5_UTILES if j5 else ())
              + (spirale.REFERENCES_UTILES if spirales else ())
              + (essais_pilote.REFERENCES_UTILES if pilote else ()))
    md += ["", "## Références", "", "### Documents utilisés"]
    md += [f"- {r}" for r in dict.fromkeys(utilises)]
    md += ["", "### Documents utiles"]
    md += [f"- {r}" for r in dict.fromkeys(utiles)]
    return "\n".join(md) + "\n"


def nom_rapport(navires: list[str]) -> str:
    if sorted(navires) == lister_navires():
        return "rapport_complet.md"
    return "rapport_complet_" + "_".join(navires) + ".md"
