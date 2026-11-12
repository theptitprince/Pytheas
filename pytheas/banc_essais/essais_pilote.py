# ETDEL © 2026 — banc d'essais : pilote automatique (changements de cap, critères du § 6.9) et recherche de ses réglages
"""Banc du pilote automatique (§ 6.9, groupe d'essais « pilote ») et recherche du gain et de la contre-barre de chaque
navire joué (`python -m pytheas.banc_essais --regler-pilote [navires]`), écrits dans la section [pilote] de sa fiche.

Conditions : navire tel qu'il est joué (tous ses modules, vent compris ; régime imposé pour un pas fixe, comme au banc
J1), eau profonde et calme (`manoeuvres.environnement_essai`), route droite au 000 à la vitesse d'essai de sa fiche
([essais]), au point d'autopropulsion ; pilote sur le gyrocompas (mesures vraies, `Monde.mesures_pilote`), méthode de
virage par défaut (taux limite du navire), limite de barre et autres réglages par défaut. Cas : changements de cap de
+30°, −30°, +90° et −90°, sans vent, puis avec un vent établi de 30 nœuds (force 7), sans rafale, venant du travers
tribord du cap à suivre (cap à suivre + 90°), comme le banc de la 0.16.0 (docs/recherches/j9a_pilote.md § 4). Sans
vent, le pilote est engagé et le cap donné au même pas ; avec vent, le pilote est engagé au 000 APPROCHE_S avant
l'ordre (son intégrale y prend le trim du vent). L'essai finit APRES_VIRAGE_S après la fin du virage de la consigne
(champ « virage » du pilote) ; sans fin de virage, à la durée limite (`duree_limite`).

Mesures, depuis l'ordre (ψ cap mesuré, ψ_c cap à suivre, e = ψ − ψ_c) :
- dépassement : plus grand écart au-delà de ψ_c dans le sens du virage ;
- écart résiduel : plus grand |e| sur la dernière minute de l'essai ;
- temps de tenue : temps après la fin du virage à partir duquel |e| ≤ 0,5° jusqu'à la fin de l'essai (0 : déjà tenu ;
  None : jamais) ;
- coups de barre (barre réelle moyenne des safrans) : mouvements d'au moins SEUIL_COUP_DEG entre deux inversions
  (`coups_de_barre`), plus grande barre, course totale (somme des mouvements).
Critères (§ 6.9) : dépassement < 2°, écart résiduel < 0,5°, ±0,5° tenu moins de 2 min après le virage.

Recherche des réglages (`chercher`) : grille GAINS × CONTRE_BARRES dans les bornes du § 6.9 (gain 0,1 à 10, contre-
barre 0 à 10), puis affinage autour du meilleur point (points à mi-chemin de ses voisins de grille, `voisins`), chaque
point essayé sur les huit cas. Critère de choix (`choisir`) : parmi les réglages qui tiennent les critères dans les huit
cas, celui dont la course totale de barre est la plus petite, soit la barre la plus calme qui tient le cap (moins
d'usure de l'appareil à gouverner et moins de résistance ajoutée par la barre, à tenue de cap égale) ; à égalité, le
plus petit gain, puis la plus petite contre-barre. Aucun réglage dans les critères : le moins hors critères (nombre de
cas hors critères, puis somme des dépassements de seuil rapportés au seuil, `MesuresCas.violation`), puis la course la plus
petite. Méthode déterministe : grille fixe, essais déterministes, répartis sur les processeurs sans effet sur les
résultats.
"""

from __future__ import annotations

import dataclasses
import datetime
import functools
import math
import multiprocessing
import os
import tempfile
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from pytheas.banc_essais.arriere import regime_impose
from pytheas.banc_essais.campagne import verifier_modules
from pytheas.banc_essais.essais_j4 import DefinitionEssai, Mesure, Trace, _n, _s
from pytheas.banc_essais.manoeuvres import (
    NOEUD, NOM_NAVIRE, _monde, a_pas_variable, environnement_essai, noms_helices, noms_safrans, point_autopropulsion,
    point_autopropulsion_pas, vitesse_essai,
)
from pytheas.commun.bibliotheque import chemin_navire, lire_navire, lister_navires, navire_joue
from pytheas.commun.protocole import MODE_PILOTE_CAP, angle_0_2pi
from pytheas.serveur.monde import PAS_NOMINAL
from pytheas.serveur.navire import modele_depuis_navire
from pytheas.serveur.pilote import (
    CONTRE_BARRE_BORNES, GAIN_BORNES, ParametresPilote, ecart_angle, parametres_fiche, taux_defaut,
)

GROUPE = "pilote"
GROUPES = (GROUPE,)
CHANGEMENTS_DEG = (30.0, -30.0, 90.0, -90.0)
VENT_NOEUDS = 30.0                    # vent fort du § 6.9 (force 7)
CAS = tuple((changement, vent) for vent in (0.0, VENT_NOEUDS) for changement in CHANGEMENTS_DEG)
# Critères du § 6.9.
DEPASSEMENT_MAX_DEG = 2.0
ECART_RESIDUEL_MAX_DEG = 0.5
TENUE_DEG = 0.5
TENUE_MAX_S = 120.0
# Déroulement (choix du banc) : trim du vent établi avant l'ordre ; essai prolongé au-delà du critère de tenue (2 min)
# pour voir le cap tenu, écart résiduel sur sa dernière minute.
APPROCHE_S = 300.0
APRES_VIRAGE_S = 300.0
FENETRE_RESIDUEL_S = 60.0
SEUIL_COUP_DEG = 0.5                  # un va-et-vient de barre plus petit n'est pas un coup de barre (choix du banc)
DECIMATION = 25                       # un point tracé toutes les 0,5 s
# Grille de la recherche, géométrique dans les bornes du § 6.9 (contre-barre : 0 compris).
GAINS = (0.25, 0.5, 1.0, 2.0, 4.0, 8.0)
CONTRE_BARRES = (0.0, 0.5, 1.0, 2.0, 4.0, 8.0)


# --- Mesures (fonctions pures) ----------------------------------------------------------------------------------------
@dataclass(frozen=True)
class MesuresCas:
    """Mesures d'un cas : degrés, secondes ; `tenue` None : ±0,5° jamais tenu jusqu'à la fin de l'essai."""

    depassement: float
    residuel: float
    tenue: float | None
    duree_virage: float | None
    coups: int
    barre_max: float
    course: float

    @property
    def conforme(self) -> bool:
        return (self.depassement < DEPASSEMENT_MAX_DEG and self.residuel < ECART_RESIDUEL_MAX_DEG
                and self.tenue is not None and self.tenue < TENUE_MAX_S)

    @property
    def violation(self) -> float:
        """Somme des dépassements de seuil rapportés au seuil (0 dans les critères ; tenue jamais atteinte : comptée
        comme APRES_VIRAGE_S)."""
        tenue = APRES_VIRAGE_S if self.tenue is None else self.tenue
        return (max(0.0, self.depassement / DEPASSEMENT_MAX_DEG - 1.0)
                + max(0.0, self.residuel / ECART_RESIDUEL_MAX_DEG - 1.0) + max(0.0, tenue / TENUE_MAX_S - 1.0))


def coups_de_barre(barre_deg: Sequence[float], seuil: float = SEUIL_COUP_DEG) -> tuple[int, float]:
    """(nombre de mouvements de barre d'au moins `seuil` entre deux inversions de sens, course totale en degrés) ; les
    va-et-vient de moins de `seuil` ne sont pas des inversions."""
    b = np.asarray(barre_deg, dtype=float)
    if b.size == 0:
        return 0, 0.0
    coups, sens, origine, extremum = 0, 0, b[0], b[0]
    for x in b[1:]:
        if sens == 0:
            if abs(x - origine) >= seuil:
                sens, extremum = (1 if x > origine else -1), x
        elif sens * (x - extremum) > 0.0:
            extremum = x
        elif sens * (extremum - x) >= seuil:
            coups, sens, origine, extremum = coups + 1, -sens, extremum, x
    if sens != 0:
        coups += 1
    return coups, float(np.sum(np.abs(np.diff(b))))


def mesurer(t: Sequence[float], ecart_deg: Sequence[float], barre_deg: Sequence[float], sens: int,
            fin_virage: float | None) -> MesuresCas:
    """Mesures d'un cas depuis l'ordre (t en s depuis l'ordre, e = ψ − ψ_c et barre réelle en degrés, `sens` +1 pour
    un virage sur tribord, `fin_virage` en s depuis l'ordre ou None)."""
    t, e = np.asarray(t, dtype=float), np.asarray(ecart_deg, dtype=float)
    hors = np.flatnonzero(np.abs(e) > TENUE_DEG)
    if fin_virage is None or (hors.size and hors[-1] == e.size - 1):
        tenue = None
    elif hors.size == 0 or t[hors[-1]] < fin_virage:
        tenue = 0.0
    else:
        tenue = float(t[hors[-1] + 1] - fin_virage)
    coups, course = coups_de_barre(barre_deg)
    return MesuresCas(depassement=max(0.0, float(np.max(sens * e))),
                      residuel=float(np.max(np.abs(e[t >= t[-1] - FENETRE_RESIDUEL_S]))), tenue=tenue,
                      duree_virage=fin_virage, coups=coups, barre_max=float(np.max(np.abs(barre_deg))), course=course)


def choisir(bilans: Mapping[tuple[float, float], Sequence[MesuresCas]]) -> tuple[float, float]:
    """Réglage (gain, contre-barre) retenu parmi les bilans des huit cas (critère de choix : en-tête)."""
    def cle(reglage):
        cas = bilans[reglage]
        return (sum(not m.conforme for m in cas), sum(m.violation for m in cas), sum(m.course for m in cas), *reglage)
    return min(bilans, key=cle)


def voisins(reglage: tuple[float, float]) -> list[tuple[float, float]]:
    """Points d'affinage autour d'un point de la grille : lui-même et les points à mi-chemin (géométrique, arithmétique
    depuis 0) de ses voisins de grille, bornes comprises, arrondis au centième."""
    def axe(valeur, grille):
        i = grille.index(valeur)
        voisins = [grille[j] for j in (i - 1, i + 1) if 0 <= j < len(grille)]
        return sorted({valeur, *(round(math.sqrt(valeur * v) if valeur > 0.0 and v > 0.0 else (valeur + v) / 2.0, 2)
                                 for v in voisins)})
    gains = axe(reglage[0], (GAIN_BORNES[0], *GAINS, GAIN_BORNES[1]))
    contre = axe(reglage[1], (*CONTRE_BARRES, CONTRE_BARRE_BORNES[1]))
    return [(g, c) for g in gains for c in contre]


# --- Simulation -------------------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Conditions:
    modele: object
    point: object
    env: object
    U0: float
    parametres: ParametresPilote


@functools.cache
def conditions(navire: str) -> Conditions:
    """Modèle complet du navire joué, point d'autopropulsion à la vitesse d'essai, paramètres du pilote de sa fiche."""
    d = regime_impose(lire_navire(navire))
    modele = modele_depuis_navire(d)
    verifier_modules(modele)
    U0, env = vitesse_essai(d), environnement_essai(d)
    helices, safrans = noms_helices(d), noms_safrans(d)
    if a_pas_variable(d):
        point = point_autopropulsion_pas(modele, U0, helices, safrans, env)
    else:
        point = point_autopropulsion(modele, U0, regime_depart=U0 / d["helices"][0]["D_P"], env=env,
                                     helices=helices, safrans=safrans)
    barre_max = min(math.radians(float(s["barre_max_deg"])) for s in d["safrans"])
    return Conditions(modele, point, env, U0, parametres_fiche(d, barre_max))


def duree_limite(parametres: ParametresPilote, changement_deg: float) -> float:
    """Durée maximale d'un essai après l'ordre (s) : quatre fois le virage au taux limite, plus APRES_VIRAGE_S."""
    return 4.0 * math.radians(abs(changement_deg)) / taux_defaut(parametres) + APRES_VIRAGE_S


@dataclass
class Serie:
    """Série décimée d'un essai, depuis l'ordre : t (s), écart au cap à suivre (°), barre réelle (°)."""

    t: list[float]
    ecart: list[float]
    barre: list[float]
    fin_virage: float | None


def essai(navire: str, changement_deg: float, vent_noeuds: float, reglage: tuple[float, float] | None = None,
          serie: bool = False) -> tuple[MesuresCas, Serie | None]:
    """Un changement de cap de `changement_deg` depuis le 000 (vent : voir l'en-tête), réglages de la fiche ou
    `reglage` (gain, contre-barre)."""
    c = conditions(navire)
    parametres = c.parametres if reglage is None else dataclasses.replace(c.parametres, gain=reglage[0],
                                                                           contre_barre=reglage[1])
    cap = angle_0_2pi(math.radians(changement_deg))
    env = c.env
    if vent_noeuds:
        venant = cap + 0.5 * math.pi     # travers tribord du cap à suivre ; vecteur vers où va l'air (n, e)
        env = dataclasses.replace(env, vent_vrai_10m=-vent_noeuds * NOEUD * np.array([math.cos(venant),
                                                                                      math.sin(venant)]))
    monde = _monde(c.modele, c.point.etat, PAS_NOMINAL, env)
    monde.parametres_pilote[NOM_NAVIRE] = parametres
    monde.recevoir(NOM_NAVIRE, c.point.ordres_propulsion)      # pas d'ordre de barre : il débrayerait le pilote
    if vent_noeuds:
        monde.regler_pilote(NOM_NAVIRE, {"mode": MODE_PILOTE_CAP})
        for _ in range(int(round(APPROCHE_S / PAS_NOMINAL))):
            monde.avancer()
        monde.regler_pilote(NOM_NAVIRE, {"cap": cap})
    else:
        monde.regler_pilote(NOM_NAVIRE, {"mode": MODE_PILOTE_CAP, "cap": cap})
    t, ecart, barre, fin = [], [], [], None
    for k in range(1, int(round(duree_limite(parametres, changement_deg) / PAS_NOMINAL)) + 1):
        monde.avancer()
        mesures = monde.mesures_pilote(NOM_NAVIRE)
        t.append(k * PAS_NOMINAL)
        ecart.append(math.degrees(ecart_angle(mesures.cap, cap)))
        barre.append(math.degrees(mesures.barre))
        if fin is None and not monde.etats[NOM_NAVIRE].discrets["pilote"]["virage"]:
            fin = t[-1]
        if fin is not None and t[-1] >= fin + APRES_VIRAGE_S:
            break
    resultat = mesurer(t, ecart, barre, 1 if changement_deg > 0 else -1, fin)
    if not serie:
        return resultat, None
    return resultat, Serie(t[::DECIMATION], ecart[::DECIMATION], barre[::DECIMATION], fin)


# --- Recherche des réglages -------------------------------------------------------------------------------------------
def _essai_cas(tache) -> MesuresCas:
    navire, reglage, changement, vent = tache
    return essai(navire, changement, vent, reglage)[0]


def _essayer(points: Mapping[str, Sequence[tuple[float, float]]], processus: int | None,
             journal: Callable[[str], None]) -> dict[str, dict[tuple[float, float], list[MesuresCas]]]:
    """Huit cas de chaque point de chaque navire, répartis sur les processeurs (ordre des résultats fixé)."""
    taches = [(navire, reglage, changement, vent) for navire, liste in points.items() for reglage in liste
              for changement, vent in CAS]
    journal(f"{len(taches)} essais ({sum(map(len, points.values()))} réglages × {len(CAS)} cas)…")
    with multiprocessing.get_context("spawn").Pool(processus or os.cpu_count()) as pool:
        mesures = pool.map(_essai_cas, taches, chunksize=1)
    bilans: dict[str, dict[tuple[float, float], list[MesuresCas]]] = {navire: {} for navire in points}
    for (navire, reglage, _, _), m in zip(taches, mesures):
        bilans[navire].setdefault(reglage, []).append(m)
    return bilans


def chercher(navires: Sequence[str], processus: int | None = None,
             journal: Callable[[str], None] = print) -> dict[str, tuple[tuple[float, float], list[MesuresCas]]]:
    """Réglage retenu de chaque navire et ses mesures dans les huit cas : grille, puis affinage (en-tête)."""
    bilans = _essayer({n: [(g, c) for g in GAINS for c in CONTRE_BARRES] for n in navires}, processus, journal)
    affinage = {n: [p for p in voisins(choisir(bilans[n])) if p not in bilans[n]] for n in navires}
    for navire, b in _essayer(affinage, processus, journal).items():
        bilans[navire].update(b)
    return {n: (choisir(bilans[n]), bilans[n][choisir(bilans[n])]) for n in navires}


def resume(mesures: Sequence[MesuresCas], vent: bool) -> tuple[float, float, float | None]:
    """Pire des quatre changements de cap sans vent ou avec vent : dépassement, écart résiduel, temps de tenue (None :
    jamais tenu)."""
    cas = [m for m, (_, v) in zip(mesures, CAS) if bool(v) == vent]
    tenues = [m.tenue for m in cas]
    return (max(m.depassement for m in cas), max(m.residuel for m in cas),
            None if None in tenues else max(tenues))


def _tenue(valeur: float | None) -> str:
    return "jamais" if valeur is None else f"{_n(valeur, 0)} s"


def bloc_fiche(navire: str, reglage: tuple[float, float], mesures: Sequence[MesuresCas],
               date: datetime.date) -> str:
    """Section [pilote] de la fiche : réglage, méthode, date et mesures."""
    sans, avec = resume(mesures, False), resume(mesures, True)
    hors = [f"{_s(changement, 0)}°{' vent' if vent else ''}" for m, (changement, vent) in zip(mesures, CAS)
            if not m.conforme]
    lignes = [
        "[pilote]",
        f"# ESTIME, méthode : banc du pilote (python -m pytheas.banc_essais --regler-pilote, {date.isoformat()}), "
        "grille gain × contre-barre",
        "# puis affinage ; barre la plus calme (course la plus petite) qui tient les critères du § 6.9 : "
        "dépassement < 2°,",
        "# écart résiduel < 0,5°, cap tenu à ±0,5° moins de 2 min après le virage ; changements de cap de ±30° et "
        "±90° à",
        f"# {_n(conditions(navire).U0 / NOEUD, 1)} nœuds, sans vent et avec vent de 30 nœuds du travers tribord du "
        "cap à suivre.",
        f"# Mesures, pire des cas sans vent / avec vent : dépassement {_n(sans[0])}° / {_n(avec[0])}°, "
        f"écart résiduel {_n(sans[1])}° / {_n(avec[1])}°,",
        f"# tenue à ±0,5° {_tenue(sans[2])} / {_tenue(avec[2])} ; course de barre "
        f"{_n(sum(m.course for m in mesures), 0)}° sur les huit cas.",
    ]
    if hors:
        lignes.append(f"# Hors critères (meilleur réglage trouvé) : {', '.join(hors)}.")
    lignes += [f"gain = {reglage[0]!r}", f"contre_barre = {reglage[1]!r}"]
    return "\n".join(lignes) + "\n"


def remplacer_section(texte: str, bloc: str) -> str:
    """Texte d'un navire.toml dont la section [pilote] est remplacée par `bloc` (ajoutée à la fin si elle manque)."""
    lignes = texte.splitlines(keepends=True)
    debut = next((i for i, ligne in enumerate(lignes) if ligne.strip() == "[pilote]"), None)
    if debut is None:
        return texte.rstrip("\n") + "\n\n" + bloc
    fin = next((i for i in range(debut + 1, len(lignes)) if lignes[i].startswith("[")), len(lignes))
    suite = "".join(lignes[fin:])
    return "".join(lignes[:debut]) + bloc + ("\n" + suite if suite else "")


def ecrire_fiche(navire: str, bloc: str) -> Path:
    """Section [pilote] écrite dans la fiche du navire, relue avant d'être écrite (une fiche refusée ne remplace pas
    celle en place)."""
    chemin = chemin_navire(navire)
    brut = chemin.read_bytes().decode("utf-8")
    fin_de_ligne = "\r\n" if "\r\n" in brut else "\n"         # celle du fichier en place
    texte = remplacer_section(brut.replace("\r\n", "\n"), bloc)
    with tempfile.TemporaryDirectory() as dossier:
        essai_fiche = Path(dossier) / "navire.toml"
        essai_fiche.write_text(texte, encoding="utf-8", newline="\n")
        lire_navire(essai_fiche)
    chemin.write_text(texte, encoding="utf-8", newline=fin_de_ligne)
    return chemin


def regler(navires: Sequence[str], processus: int | None = None, journal: Callable[[str], None] = print) -> list[str]:
    """Recherche et écriture du réglage de chaque navire ; rend les navires restés hors critères."""
    hors: list[str] = []
    date = datetime.date.today()
    for navire, (reglage, mesures) in chercher(navires, processus, journal).items():
        ecrire_fiche(navire, bloc_fiche(navire, reglage, mesures, date))
        sans, avec = resume(mesures, False), resume(mesures, True)
        conforme = all(m.conforme for m in mesures)
        if not conforme:
            hors.append(navire)
        journal(f"{navire} : gain {reglage[0]:g}, contre-barre {reglage[1]:g} ; dépassement {_n(sans[0])}° / "
                f"{_n(avec[0])}°, résiduel {_n(sans[1])}° / {_n(avec[1])}°, tenue {_tenue(sans[2])} / "
                f"{_tenue(avec[2])} (sans / avec vent) ; {'dans les critères' if conforme else 'HORS CRITÈRES'}")
    return hors


def navires_joues() -> list[str]:
    return [navire for navire in lister_navires() if navire_joue(lire_navire(navire))]


# --- Banc (rapport complet) -------------------------------------------------------------------------------------------
def essai_rapport(navire: str, changement: float, vent: float):
    m, s = essai(navire, changement, vent, serie=True)
    p = conditions(navire).parametres
    titre = f"{navire} : pilote, cap {_s(changement, 0)}°, {'vent de 30 nœuds' if vent else 'sans vent'}"
    mesures = [
        Mesure("réglages du pilote (fiche) : gain ; contre-barre", f"{p.gain:g} ; {p.contre_barre:g}"),
        Mesure("dépassement", f"{_n(m.depassement)}°", f"< {_n(DEPASSEMENT_MAX_DEG, 0)}°", "critère",
               m.depassement < DEPASSEMENT_MAX_DEG, essai="§ 6.9"),
        Mesure("écart résiduel (dernière minute)", f"{_n(m.residuel)}°", f"< {_n(ECART_RESIDUEL_MAX_DEG, 1)}°",
               "critère", m.residuel < ECART_RESIDUEL_MAX_DEG, essai="§ 6.9"),
        Mesure("cap tenu à ±0,5° après la fin du virage", _tenue(m.tenue), f"< {_n(TENUE_MAX_S, 0)} s", "critère",
               m.tenue is not None and m.tenue < TENUE_MAX_S, essai="§ 6.9"),
        Mesure("durée du virage de la consigne", _tenue(m.duree_virage)),
        Mesure("coups de barre (≥ 0,5°) ; plus grande barre ; course", f"{m.coups} ; {_n(m.barre_max, 1)}° ; "
               f"{_n(m.course, 0)}°"),
    ]
    return mesures, [Trace(f"pilote_{changement:+.0f}{'_vent' if vent else ''}", s, GROUPE, titre)]


def definitions(navire: str, groupes) -> list[DefinitionEssai]:
    if GROUPE not in groupes or not navire_joue(lire_navire(navire)):
        return []
    return [DefinitionEssai(navire, "pilote", GROUPE,
                            f"Pilote : changement de cap de {_s(changement, 0)}°, "
                            f"{'vent de 30 nœuds du travers tribord du cap à suivre' if vent else 'sans vent'}",
                            "§ 6.9 (critères du banc du pilote)", functools.partial(essai_rapport, navire, changement,
                                                                                     vent))
            for changement, vent in CAS]


def tracer(trace: Trace, chemin) -> None:
    """Écart au cap à suivre et barre réelle en fonction du temps depuis l'ordre."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    s = trace.serie
    fig, (ax_e, ax_b) = plt.subplots(2, 1, figsize=(10, 5.6), sharex=True)
    ax_e.plot(s.t, s.ecart, linewidth=1.2, label="ψ − ψ_c (°)")
    for y in (-TENUE_DEG, TENUE_DEG):
        ax_e.axhline(y, color="#888888", linewidth=0.8, linestyle="--")
    ax_b.plot(s.t, s.barre, linewidth=1.2, color="#eb6834", label="barre réelle (°, > 0 tribord)")
    if s.fin_virage is not None:
        for ax in (ax_e, ax_b):
            ax.axvline(s.fin_virage, color="#2a6fdb", linewidth=0.8)
    ax_e.set_title(trace.titre, loc="left", fontsize=10)
    ax_b.set_xlabel("t depuis l'ordre (s) ; trait bleu : fin du virage de la consigne")
    for ax in (ax_e, ax_b):
        ax.grid(True)
        ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(chemin, dpi=110)
    plt.close(fig)


REFERENCES = (
    "Pytheas — cahier des charges, § 6.9 (pilote automatique : loi, réglages, critères du banc du pilote, décision "
    "d'ETDEL) ; docs/recherches/j9a_pilote.md § 4 (banc de la 0.16.0 : cas, vent de 30 nœuds du travers tribord).",
)
REFERENCES_UTILES = (
    "OMI — Résolution MSC.64(67), annexe 3 (1996), Performance standards for heading control systems.",
    "Nomoto K., Taguchi T., Honda K., Hirano S. (1957), On the steering qualities of ships, International "
    "Shipbuilding Progress 4(35).",
)
