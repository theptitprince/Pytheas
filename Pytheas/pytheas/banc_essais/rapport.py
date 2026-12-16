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
from pytheas.banc_essais.campagne import Campagne, Ligne, criteres_plausibilite, statut_publie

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

# Étape bi-hélice (0.5.0) : ajoutées quand une campagne porte sur le ferry de 100 m de l'université d'Hiroshima.
REFERENCES_FERRY = (
    "Okuda R., Yasukawa H., Sano M., Hirata N., Furukawa Y., Matsuda A. (2021). Shallow Water Maneuvering "
    "Simulation of a Twin-Screw Ship by the MMG-Based Equivalent Single Rudder Model. Conf. Proc. JASNAOE 32:479-484, "
    "Tableau 3, Fig. 4, 8 et 11, éq. 11 à 22. https://doi.org/10.14856/conf.32.0_479",
    "Okuda R., Suzuki T., Yasukawa H., Sano M., Hirata N., Matsuda A. (2019). Effect of Propeller Rotation Direction "
    "on Maneuverability of a Twin-Propeller and Twin-Rudder Ship. Conf. Proc. JASNAOE 28:511-516, Tableaux 4 à 6. "
    "https://doi.org/10.14856/conf.28.0_511",
    "Okuda R., Yasukawa H., Sano M., Hirata N., Matsuda A. (2019). Conf. Proc. JASNAOE 29:477-482 (jeu A : R′₀, K_T "
    "par bord). https://doi.org/10.14856/conf.29.0_477",
    "Yasukawa H., Hirata N., Tanaka S., Ito S. (2011). Caractéristiques hydrodynamiques de manœuvre d'un navire "
    "bi-hélice bi-safran avec propulseur d'étrave (en japonais). J. Japan Inst. Navig. 125:209-219, texte p. 214 "
    "(f_x, f_y, f_n). https://doi.org/10.9749/jin.125.209",
)
REFERENCES_FERRY_UTILES = (
    "Okuda R. et al. (2022). Maneuvering simulations of twin-propeller and twin-rudder ship in shallow water using "
    "equivalent single rudder model. J Mar Sci Technol 27:948-970 (non lu : arbitrerait x′_Hβ et Y′_vvv).",
    "Okuda R. et al. (2024). A study on berthing and unberthing of a single-shaft ship with a bow thruster. "
    "J Mar Sci Technol 29:53-74 (modèle de propulseur d'étrave, éq. 2 et 6).",
)

# Étape « ferry classe E-Flexer » (0.6.0) : ajoutées quand une campagne porte sur ce navire.
REFERENCES_COTE_D_OPALE = (
    "Fiche de construction du ferry classe E-Flexer (document de travail du projet, 26/10/2026) : valeurs, méthodes et "
    "essais de plausibilité E0 à E9 (§ 3 à § 5), sources ouvertes datées (§ 7).",
    "Yasukawa H., Hirata N., Tanaka S., Ito S. (2011). J. Japan Inst. Navig. 125:209-219, texte p. 214 (f_y = 0,25 et "
    "f_n = 0,55 à Fn = 0,1). https://doi.org/10.9749/jin.125.209",
    "Takenaka A., Matsuda A., Yasukawa H. (2024). Turning simulations of a ship using side thrusters. Conf. Proc. "
    "JASNAOE 39:283-290 (pivotement calculé contre mesuré).",
    "Triet P.M., Thien P.Q., Hieu N.K. (2018). CFD simulation for the Wageningen B-Series propeller characteristics in "
    "open-water condition using k-epsilon turbulence model. Sci. Technol. Dev. J. – Eng. Technol. 1(1):35-42, "
    "tableaux VI et VII (série B, hélice B3-45).",
    "MIT OpenCourseWare 2.611 Marine Power and Propulsion (2006), notes « Using KT and KQ for design », p. 1 à 7 "
    "(série B, hélice B5-75, P/D = 1,0).",
)
REFERENCES_COTE_D_OPALE_UTILES = (
    "Oosterveld M.W.C., van Oossanen P. (1975). Further computer-analyzed data of the Wageningen B-screw series. "
    "International Shipbuilding Progress 22:251-262 (non lu : payant).",
    "Barnitsas M.M., Ray D., Kinley P. (1981). KT, KQ and efficiency curves for the Wageningen B-series propellers. "
    "University of Michigan, publication 237 (dépôt Deep Blue, non consulté : accès bloqué par une vérification "
    "anti-robot).",
    "OMI — Résolution A.601(15), Provision and display of manoeuvring information on board ships (fiche pilote attendue "
    "d'ETDEL pour le calage).",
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
            "—" if ligne.cible is None else statut_publie(c, ligne),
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
    if c.variante is not None:
        lignes.append(f"Variante : {c.libelle_variante}")
    if c.conditions:
        lignes.append(f"Conditions d'essai publiées : {c.conditions}")
    if c.desactives:
        lignes.append(f"Modèle comparé sans les modules {', '.join(c.desactives)} (absents du modèle des valeurs "
                      f"calculées publiées) ; coût d'un pas mesuré sur le modèle complet.")
    if c.point is not None:
        p = c.point
        lignes.append(f"Point d'autopropulsion : n = {_nombre(p.regime, 6)} tr/s ({_nombre(60 * p.regime, 3)} tr/min) ; "
                      f"résidus u̇ = {p.u_point:.2e} m/s², v̇ = {p.v_point:.2e} m/s², ṙ = {p.r_point:.2e} rad/s² "
                      f"({p.iterations} évaluations)")
        if c.helices and p.pas is not None:
            lignes.append(f"  pas variable : pas ordonné {_nombre(p.pas, 6)} de P_D_max sur chaque ligne d'arbres "
                          f"({', '.join(c.helices)}), régime constant ; giration à la barre maximale, "
                          f"{_nombre(math.degrees(c.barre_giration), 1)}°")
        elif c.helices:
            lignes.append(f"  même régime ordonné sur chaque ligne d'arbres ({', '.join(c.helices)})")
        if c.regime_publie is not None:
            lignes.append(f"  régime publié au point d'essai : {_nombre(c.regime_publie, 2)} tr/s (écart "
                          f"{_nombre(100 * (p.regime / c.regime_publie - 1), 2)} %)")
        if c.regime_recalcule is not None:
            lignes.append(f"  recalculé sur les seules valeurs publiées (R′₀, K_T par bord, sillage du jeu B, t_P) : "
                          f"{_nombre(c.regime_recalcule, 4)} tr/s (écart "
                          f"{_nombre(100 * (p.regime / c.regime_recalcule - 1), 3)} %)")
    for sens, ind in c.indices.items():
        lignes.append(f"Giration {SENS[sens]} : transfert à 90° = {_nombre(_div(ind.transfert, c.Lpp), 3)} Lpp ; "
                      f"cap 90° à t = {_nombre(ind.temps_90, 1)} s ; cap 180° à t = {_nombre(ind.temps_180, 1)} s")
    if not c.omi_applicable:
        lignes.append(f"Critères OMI non applicables : Lpp = {_nombre(c.Lpp, 2)} m < "
                      f"{_nombre(references.LONGUEUR_MIN_OMI, 0)} m (maquette).")
    lignes.append("")
    lignes.append(tableau_texte(c))
    for l in c.lignes:
        if l.cible is not None and statut_publie(c, l) == "écart consigné":
            e = references.ECARTS_CONSIGNES[(c.cle, l.grandeur, l.sens)]
            lignes.append(f"Écart consigné, {references.LIBELLES[l.grandeur]}, {SENS[l.sens]} : {e.source}, bande "
                          f"±{_nombre(e.bande, 4)}")
    libres = [l for l in c.lignes if l.essai_libre is not None]
    if libres:
        lignes.append("")
        source = references.SOURCES_ESSAIS_LIBRES.get(c.navire, "Essais libres de maquette")
        lignes.append(f"{source} (information, écart consigné sans correction) :")
        for l in libres:
            if references.EST_UN_ANGLE[l.grandeur]:
                ecart = None if l.valeur is None else l.valeur - l.essai_libre
                lignes.append(f"  {references.LIBELLES[l.grandeur]}, {SENS[l.sens]} : essai libre "
                              f"{_nombre(l.essai_libre, 1)}°, calculé {_nombre(l.valeur, 1)}°, "
                              f"écart {_nombre(ecart, 1)}°")
            else:
                ecart = None if l.valeur is None else 100.0 * (l.valeur / l.essai_libre - 1.0)
                lignes.append(f"  {references.LIBELLES[l.grandeur]}, {SENS[l.sens]} : essai libre "
                              f"{_nombre(l.essai_libre, 2)} Lpp, calculé {_nombre(l.valeur, 2)} Lpp, "
                              f"écart {_nombre(ecart, 1)} %")
    lignes += _resume_bihelice(c)
    lignes += _resume_pas_variable(c)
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


def _resume_bihelice(c: Campagne) -> list[str]:
    """Lignes d'arbres seules, moment des hélices N_P, propulseurs latéraux (rien pour un mono-hélice)."""
    lignes: list[str] = []
    if c.lignes_seules:
        arret = "en drapeau" if c.pas_variable else "stoppée"
        lignes += ["", f"Une seule ligne d'arbres en avant (l'autre {arret}, barre 0, depuis la route droite) :"]
        for stoppee, essai in c.lignes_seules.items():
            cote = "tribord" if essai.delta_psi > 0 else "bâbord"
            lignes.append(f"  ligne {stoppee} {arret} : Δψ = {_nombre(math.degrees(essai.delta_psi), 1)}° et "
                          f"r = {_nombre(math.degrees(essai.r_fin), 3)} °/s à t′ = {_nombre(essai.duree_adim, 0)} ; "
                          f"abattée sur {cote}")
    if c.controles_NP:
        lignes += ["", "Moment des hélices en route droite, N_P = (1 − t_P)(T_bâbord − T_tribord)·y_P "
                       "(Okuda et al. 2021, éq. 11) :"]
        for k in c.controles_NP:
            ecart = None if k.N_P_attendu == 0 else 100.0 * (k.N_P / k.N_P_attendu - 1.0)
            ecart_pub = None if k.N_P_publie == 0 else 100.0 * (k.N_P / k.N_P_publie - 1.0)
            lignes.append(f"  n bâbord {_nombre(k.regimes['babord'], 3)}, tribord {_nombre(k.regimes['tribord'], 3)} "
                          f"tr/s : T = {_nombre(k.poussees['babord'], 4)} et {_nombre(k.poussees['tribord'], 4)} N ; "
                          f"N_P = {k.N_P:.5g} N·m (formule {k.N_P_attendu:.5g}, écart {_nombre(ecart, 4)} % ; "
                          f"K_T publiés {k.N_P_publie:.5g}, écart {_nombre(ecart_pub, 2)} %) ; "
                          f"Y_P = {k.Y_P:.3g} N")
    for e in c.propulseurs:
        lignes += ["", f"Propulseur « {e.nom} » (poussée maximale attendue {_nombre(e.T_attendue / 1000, 2)} kN, "
                       f"x = {_nombre(e.x_attendu, 2)} m ; ordre +1 = vers tribord) :"]
        lignes.append(f"  montée de 0 à 99,9 % en {_nombre(e.temps_montee, 2)} s ; au repos, ordre +1 : "
                      f"X = {_nombre(e.X0, 1)} N, Y = {_nombre(e.Y0, 1)} N, N = {_nombre(e.N0 / 1000, 2)} kN·m "
                      f"(N/Y = {_nombre(_div(e.N0, e.Y0) if e.Y0 else None, 3)} m) ; ordre +0,5 : "
                      f"Y = {_nombre(e.Y_moitie, 1)} N ; ordre −1 : Y = {_nombre(e.Y_oppose, 1)} N")
        lignes.append(f"  accélérations au repos : v̇ = {e.v_point0:.4e} m/s² (attendu {e.v_point0_attendu:.4e}), "
                      f"ṙ = {e.r_point0:.4e} rad/s² (attendu {e.r_point0_attendu:.4e}) ; "
                      f"r à {_nombre(e.rotation.t[-1], 0)} s = {_nombre(math.degrees(e.r_60), 3)} °/s (borne sans "
                      f"amortissement {_nombre(math.degrees(e.r_point0_attendu * e.rotation.t[-1]), 3)} °/s)")
        for pr in e.reduction:
            lignes.append(f"  Fn = {_nombre(pr.Fn, 2)} : Y/Y₀ = {_nombre(_div(pr.Y, e.Y0), 3)}, "
                          f"N/N₀ = {_nombre(_div(pr.N, e.N0), 3)}, X/Y₀ = {_nombre(_div(pr.X, e.Y0), 3)} "
                          f"(ordre −1 : X/Y₀ = {_nombre(_div(pr.X_ordre_negatif, e.Y0), 3)})")
    return lignes


def _kW(x: float | None) -> str:
    return _nombre(None if x is None else x / 1000.0, 0)


def _resume_pas_variable(c: Campagne) -> list[str]:
    """Essais de l'étape « ferry classe E-Flexer » (0.6.0) : vitesse et puissance (E1, E2), propulseurs (E7, E8)."""
    lignes: list[str] = []
    criteres = criteres_plausibilite(c)
    if criteres:
        lignes += ["", "Essais de plausibilité à critère chiffré (contrat de l'étape, § 3) :"]
        lignes += [f"  {essai} : {_verdict(verdict)} — {detail}" for essai, verdict, detail in criteres]
    v = c.vitesse
    if v is not None:
        lignes += ["", f"E1 — vitesse et puissance sur deux lignes, modèle complet, résistance de l'air comprise (puissance maximale {_kW(v.puissance_max_totale)} kW) :"]
        for noeuds_, pt in sorted(v.autour.items()):
            par_ligne = ", ".join(f"{nom} {_kW(h['puissance'])} kW (P/D {_nombre(h['P_D'], 3)}"
                                  f"{', limiteur' if h['limite_charge'] else ''})" for nom, h in pt.helices.items())
            lignes.append(f"  {_nombre(noeuds_, 1)} nœuds : {_kW(pt.puissance_totale)} kW "
                          f"({_nombre(100 * pt.puissance_totale / v.puissance_max_totale, 1)} %), pas "
                          f"{_nombre(pt.point.pas, 4)} ; {par_ligne}")
        for fraction, pt in sorted(v.a_puissance.items()):
            lignes.append(f"  à {_nombre(100 * fraction, 1)} % : {_nombre(pt.noeuds, 3)} nœuds (pas {_nombre(pt.point.pas, 4)})")
        if v.une_ligne:
            lignes += ["", "E2 — une ligne au pas maximal, l'autre en drapeau, route droite tenue à la barre :"]
        for drapeau, eq in v.une_ligne.items():
            actives = {nom: h for nom, h in eq.helices.items() if nom != drapeau}
            par_ligne = ", ".join(f"{nom} {_kW(h['puissance'])} kW (P/D {_nombre(h['P_D'], 3)}"
                                  f"{', limiteur' if h['limite_charge'] else ''})" for nom, h in actives.items())
            lignes.append(f"  ligne {drapeau} en drapeau : {_nombre(eq.vitesse / (1852 / 3600), 3)} nœuds ; "
                          f"barre de route {_nombre(math.degrees(eq.barre), 2)}° ; dérive "
                          f"{_nombre(math.degrees(eq.derive), 2)}° ; {par_ligne}")
        for essai, message in v.erreurs.items():
            lignes.append(f"  {essai} : non obtenu ({message})")
    if c.propulseurs_repos is not None:
        r = c.propulseurs_repos
        lignes += ["", "Propulseurs latéraux, tous à l'ordre +1, navire stoppé, lignes au pas nul :"]
        lignes.append(f"  ensemble : X = {_nombre(r.X / 1000, 2)} kN, Y = {_nombre(r.Y / 1000, 2)} kN, "
                      f"N = {_nombre(r.N / 1e6, 3)} MN·m (N/Y = {_nombre(_div(r.N, r.Y) if r.Y else None, 2)} m)")
        for nom, d in r.par_propulseur.items():
            lignes.append(f"  {nom} : Y = {_nombre(d.get('Y', math.nan) / 1000, 2)} kN, "
                          f"N = {_nombre(d.get('N', math.nan) / 1e6, 3)} MN·m")
        if c.reduction_propulseurs:
            lignes.append("E8 — efficacité en route (lignes au pas d'autopropulsion, ordre +1) :")
        for e in c.reduction_propulseurs:
            lignes.append(f"  {_nombre(e.U / (1852 / 3600), 2)} nœuds (Fn = {_nombre(e.Fn, 3)}) : "
                          f"Y/Y₀ = {_nombre(_div(e.Y, r.Y), 3)}, N/N₀ = {_nombre(_div(e.N, r.N), 3)}, "
                          f"X/Y₀ = {_nombre(_div(e.X, r.Y), 3)}")
    if c.evitage is not None:
        e = c.evitage
        lignes += ["", "E7 — évitage sur place, propulseurs à +1, lignes au pas nul, barre 0 (depuis l'arrêt) :"]
        lignes.append(f"  cap 90° à {_nombre(e.temps_90, 1)} s, 180° à {_nombre(e.temps_180, 1)} s ; r maximal "
                      f"{_nombre(math.degrees(e.r_max), 3)} °/s, r final {_nombre(math.degrees(e.r_fin), 3)} °/s "
                      f"(ṙ final {e.r_point_fin:.2e} rad/s²) ; point de pivot x = "
                      f"{_nombre(e.x_pivot_fin, 1)} m ({_nombre(_div(e.x_pivot_fin, c.Lpp), 3)} Lpp) ; "
                      f"déplacement du milieu {_nombre(e.deplacement_fin, 1)} m")
    return lignes


def rapport_markdown(campagnes: list[Campagne], images: dict[str, list[Path]] | None = None) -> str:
    """Rapport J1 en Markdown : une section par navire, puis la liste des références."""
    images = images or {}
    date = _dt.date.today().isoformat()
    ferry = any(c.navire.startswith("ferry_hiroshima") for c in campagnes)
    cote_d_opale = any(c.navire == "ferry_cote_d_opale" for c in campagnes)
    titre = ("# Banc d'essais Pytheas — giration, zig-zag et essais bi-hélice" if ferry or cote_d_opale
             else "# Banc d'essais Pytheas — giration et zig-zag (jalon J1)")
    md = ["<!-- ETDEL © 2026 — rapport du banc d'essais (généré par python -m pytheas.banc_essais) -->", "",
          titre, "",
          f"Généré le {date}. Conditions : eau profonde, calme, route droite établie à U₀, régime d'hélice constant "
          "fixé au point d'autopropulsion, ordre de barre à t = 0. Grandeurs au milieu du navire (définitions OMI "
          "MSC.137(76)) ; pour l'avance et le diamètre tactique, tout point de l'axe longitudinal donne la même valeur, "
          "puisque le navire est alors en travers puis à contre-route. Les écarts sont consignés, jamais corrigés.", ""]
    for c in campagnes:
        md += [f"## {c.cle}", "", "```", resume_texte(c), "```", ""]
        for chemin in images.get(c.cle, []):
            md += [f"![{chemin.stem}]({chemin.name})", ""]
    md += ["## Références", "", "### Documents utilisés"]
    md += [f"- {r}" for r in REFERENCES_UTILISEES + (REFERENCES_FERRY if ferry else ())
           + (REFERENCES_COTE_D_OPALE if cote_d_opale else ())]
    md += ["", "### Documents utiles"]
    md += [f"- {r}" for r in REFERENCES_UTILES + (REFERENCES_FERRY_UTILES if ferry else ())
           + (REFERENCES_COTE_D_OPALE_UTILES if cote_d_opale else ())]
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
                    label=f"δ = {sens * math.degrees(c.barre_giration):+.0f}°".replace("-", "−")
                          + f" : A′ = {_nombre(_div(ind.avance, c.Lpp))}, "
                          f"D′_T = {_nombre(_div(ind.diametre_tactique, c.Lpp))}")
        ax.set_aspect("equal")
        ax.set_xlabel("Est / Lpp (milieu du navire)")
        ax.set_ylabel("Nord / Lpp (route initiale au Nord)")
        ax.set_title(f"{c.cle} — giration {math.degrees(c.barre_giration):.0f}°", loc="left")
        ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncols=1)
        chemin = dossier / f"{_fichier(c)}_giration.png"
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
            ax.set_title(f"{c.cle} — zig-zag {sens * barre_deg:+d}/{sens * barre_deg:+d} : "
                         f"1er dépassement {_nombre(_deg(dep.depassement_1), 1)}°, "
                         f"2e {_nombre(_deg(dep.depassement_2), 1)}°", loc="left", fontsize=10)
            ax.legend(frameon=False, loc="upper right", fontsize=8)
        axes[-1, 0].set_xlabel("t′ = t·U₀/Lpp")
        chemin = dossier / f"{_fichier(c)}_zigzag_{barre_deg}.png"
        fig.tight_layout()
        fig.savefig(chemin, dpi=130)
        plt.close(fig)
        chemins.append(chemin)

    if c.lignes_seules:
        fig, ax = plt.subplots(figsize=(8, 3.6))
        for (stoppee, essai), couleur in zip(c.lignes_seules.items(), (COULEURS[+1], COULEURS[-1])):
            rec = essai.rec
            ax.plot(rec.t * c.U0 / c.Lpp, [math.degrees(x - rec.psi[0]) for x in rec.psi], color=couleur,
                    linewidth=1.6, label=f"ligne {stoppee} stoppée")
        ax.set_xlabel("t′ = t·U₀/Lpp")
        ax.set_ylabel("ψ − ψ₀ (degrés)")
        ax.set_title(f"{c.cle} — une seule ligne d'arbres en avant, barre 0", loc="left", fontsize=10)
        ax.legend(frameon=False, fontsize=8)
        chemin = dossier / f"{_fichier(c)}_ligne_seule.png"
        fig.tight_layout()
        fig.savefig(chemin, dpi=130)
        plt.close(fig)
        chemins.append(chemin)

    if c.evitage is not None:
        rec = c.evitage.rec
        fig, axes = plt.subplots(2, 1, figsize=(8, 5.4), sharex=True)
        axes[0].plot(rec.t, [math.degrees(x - rec.psi[0]) for x in rec.psi], color=COULEURS[+1], linewidth=1.6,
                     label="ψ − ψ₀ (°)")
        axes[0].set_ylabel("degrés")
        axes[0].legend(frameon=False, fontsize=8)
        axes[0].set_title(f"{c.cle} — évitage sur place, propulseurs à +1, lignes au pas nul", loc="left", fontsize=10)
        axes[1].plot(rec.t, [math.degrees(x) for x in rec.nu[:, 5]], color=COULEURS[-1], linewidth=1.6, label="r (°/s)")
        axes[1].plot(rec.t, rec.nu[:, 1], color=ENCRE_2, linewidth=1.0, label="v (m/s)")
        axes[1].set_xlabel("t (s)")
        axes[1].legend(frameon=False, fontsize=8)
        chemin = dossier / f"{_fichier(c)}_evitage.png"
        fig.tight_layout()
        fig.savefig(chemin, dpi=130)
        plt.close(fig)
        chemins.append(chemin)

    for e in c.propulseurs:
        rec = e.rotation
        fig, axes = plt.subplots(2, 1, figsize=(8, 5.4), sharex=True)
        axes[0].plot(rec.t, [math.degrees(x) for x in rec.nu[:, 5]], color=COULEURS[+1], linewidth=1.6,
                     label="r (°/s)")
        axes[0].plot(rec.t, [math.degrees(e.r_point0_attendu) * x for x in rec.t], color=ENCRE_2, linewidth=1.0,
                     linestyle="--", label="borne sans amortissement ṙ₀·t")
        axes[0].set_ylabel("°/s")
        axes[0].legend(frameon=False, fontsize=8)
        axes[0].set_title(f"{c.cle} — propulseur {e.nom} à l'arrêt, ordre +1 à t = 0", loc="left", fontsize=10)
        axes[1].plot(rec.t, rec.actionneur(f"propulseur_{e.nom}"), color=COULEURS[-1], linewidth=1.6,
                     label="ordre réel")
        axes[1].plot(rec.t, rec.nu[:, 1], color=ENCRE_2, linewidth=1.0, label="v (m/s)")
        axes[1].set_xlabel("t (s)")
        axes[1].legend(frameon=False, fontsize=8)
        chemin = dossier / f"{_fichier(c)}_propulseur_{e.nom}.png"
        fig.tight_layout()
        fig.savefig(chemin, dpi=130)
        plt.close(fig)
        chemins.append(chemin)
    return chemins


def _fichier(c: Campagne) -> str:
    """Préfixe des fichiers d'une campagne : le navire, suivi de la variante s'il y en a une."""
    return c.navire if c.variante is None else f"{c.navire}_{c.variante}"


def _deg(x: float | None) -> float | None:
    return None if x is None else math.degrees(x)
