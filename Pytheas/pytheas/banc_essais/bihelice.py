# ETDEL © 2026 — banc d'essais : contrôles des navires à deux lignes d'arbres et à propulseur latéral
"""Contrôles propres à l'étape bi-hélice (contrat 0.5.0, § 3, lot V), le navire restant une boîte noire.

Le navire n'est connu que par les interfaces du contrat : ordres `regime_<nom>` par ligne d'arbres et
`propulseur_<nom>` (fraction de −1 à +1, > 0 pousse l'étrave sur tribord), actionneur `propulseur_<nom>`,
contexte publié `ctx["helices"]` (T de chaque hélice) et `ctx["propulseurs"]` (Fn…), efforts de chaque module
(`manoeuvres.efforts_par_module`). Les valeurs attendues viennent des publications (`references`), jamais du
code ni du navire.toml testés.

- **Une seule ligne d'arbres en avant** (l'autre stoppée, barre à zéro) depuis la route droite établie : le navire
  abat du côté de la ligne stoppée (la poussée de la ligne restée en avant, appliquée à son ordonnée, donne
  N = −y·X : ligne bâbord seule, y = −y_P, N > 0, abattée sur tribord).
- **Moment des hélices** : N_P = (1 − t_P)·(T_bâbord − T_tribord)·y_P et X_P = (1 − t_P)·(T_bâbord + T_tribord)
  (Okuda et al. 2021, éq. 11, indice 1 tribord, 2 bâbord, y_P ordonnée de l'arbre tribord), avec t_P et y_P
  publiés et les poussées publiées dans le contexte ; en route droite, les poussées sont aussi recalculées sur les
  K_T publiés par bord (2019A) et le sillage du jeu B (2021, éq. 15).
- **Propulseur latéral à l'arrêt** : montée de la poussée, signes (Y, N, abattée), proportionnalité à
  ordre·|ordre|, accélérations initiales comparées à la solution des équations du mouvement (§ 5.2) au repos,
  vitesse de rotation après 60 s ; **réduction avec la vitesse** (f_X, f_Y, f_N de Yasukawa et al. 2011).
"""

from __future__ import annotations

import copy
import math
from dataclasses import dataclass, field

import numpy as np

from pytheas.banc_essais import references
from pytheas.banc_essais.manoeuvres import (
    G_NORMALE, Enregistrement, PointAutopropulsion, efforts_par_module, etablir_actionneurs, ordres_pas,
    ordres_regime, simuler_programme,
)
from pytheas.commun.types import Commandes, EnvironnementLocal
from pytheas.serveur.integrateur import ModeleNavire, evaluer
from pytheas.serveur.monde import PAS_NOMINAL

MODULE_HELICES = "helices"
MODULE_PROPULSEURS = "propulseurs_lateraux"


# --- Une seule ligne d'arbres ------------------------------------------------------------------------
@dataclass
class LigneSeule:
    ligne_stoppee: str
    rec: Enregistrement
    duree_adim: float

    @property
    def r_fin(self) -> float:
        return float(self.rec.nu[-1, 5])

    @property
    def delta_psi(self) -> float:
        return float(self.rec.psi[-1] - self.rec.psi[0])


def essai_ligne_seule(modele: ModeleNavire, point: PointAutopropulsion, U0: float, Lpp: float,
                      ligne_stoppee: str, dt: float = PAS_NOMINAL, env: EnvironnementLocal | None = None,
                      duree_adim: float = 10.0) -> LigneSeule:
    """Depuis la route droite établie à U₀ (deux lignes au régime d'autopropulsion), la ligne `ligne_stoppee` est
    stoppée (régime ordonné 0) à t = 0, l'autre garde son régime, barre à zéro ; durée duree_adim·Lpp/U₀.

    Navire à pas variable (point.pas renseigné, contrat 0.6.0) : la ligne est débrayée et son hélice mise en drapeau
    (« drapeau_<nom> » = 1, pas ordonné nul), l'autre garde le pas du point."""
    if ligne_stoppee not in point.helices:
        raise ValueError(f"ligne « {ligne_stoppee} » inconnue : {point.helices}")
    if point.pas is not None:
        pas = {nom: (0.0 if nom == ligne_stoppee else point.pas) for nom in point.helices}
        programme = [(0.0, {**point.ordres_barre(0.0),
                            **ordres_pas(point.helices, pas, {ligne_stoppee: True})})]
        rec = simuler_programme(modele, point.etat, programme, duree_adim * Lpp / U0, dt, env, U0, Lpp,
                                point.regime, essai=f"ligne {ligne_stoppee} en drapeau")
        return LigneSeule(ligne_stoppee, rec, duree_adim)
    regimes = {nom: (0.0 if nom == ligne_stoppee else point.regime) for nom in point.helices}
    programme = [(0.0, {"barre": 0.0, **ordres_regime(point.helices, regimes)})]
    rec = simuler_programme(modele, point.etat, programme, duree_adim * Lpp / U0, dt, env, U0, Lpp,
                            point.regime, essai=f"ligne {ligne_stoppee} stoppée")
    return LigneSeule(ligne_stoppee, rec, duree_adim)


# --- Moment des hélices N_P --------------------------------------------------------------------------
@dataclass
class ControleNP:
    regimes: dict[str, float]           # tr/s par ligne
    poussees: dict[str, float]          # N, publiées dans ctx["helices"]
    poussees_publiees: dict[str, float]  # N, recalculées sur les K_T publiés (route droite)
    X_P: float                          # efforts du module « helices » (N, N·m)
    Y_P: float
    N_P: float
    X_P_attendu: float                  # (1 − t_P)(T_bd + T_td), poussées du contexte
    N_P_attendu: float                  # (1 − t_P)(T_bd − T_td)·y_P, poussées du contexte
    N_P_publie: float                   # même formule, poussées recalculées sur les K_T publiés


def controle_N_P(modele: ModeleNavire, point: PointAutopropulsion, U0: float, regimes: dict[str, float],
                 donnees: references.DonneesFerry, env: EnvironnementLocal | None = None) -> ControleNP:
    """Efforts des hélices en route droite à U₀ (v = r = 0, barre 0) sous des régimes par ligne donnés.

    Contrat 0.5.0 § 2.1 : y_P > 0 à tribord ; noms « babord » et « tribord ». Les régimes sont ordonnés et les
    actionneurs établis à vitesse tenue constante (`etablir_actionneurs`).
    """
    env = env or EnvironnementLocal()
    cmd = Commandes({"barre": 0.0, **ordres_regime(point.helices, regimes)})
    etat = etablir_actionneurs(modele, point.etat, cmd, env)
    efforts, ctx = efforts_par_module(modele, etat, cmd, env)
    e = efforts[MODULE_HELICES]
    poussees = {nom: float(ctx["helices"][i]["T"]) for i, nom in enumerate(point.helices)}
    T_bd, T_td = poussees["babord"], poussees["tribord"]
    t_P, y_P = references.T_P_FERRY, donnees.y_P
    rho = env.masse_volumique_eau
    w_max, beta_max, C0 = references.SILLAGE_JEU_B
    u_a = U0 * (1.0 - w_max * math.exp(C0 * beta_max ** 2))           # route droite : β_P = 0 (éq. 15)
    publiees = {}
    for nom, k in (("tribord", references.K_T_TRIBORD), ("babord", references.K_T_BABORD)):
        n, D = regimes[nom], donnees.D_P
        # T = ρ·n²·D⁴·K_T(J), J = u_a/(n·D), écrit sans division : ρ·D²·(k0·n²·D² + k1·n·D·u_a + k2·u_a²)
        publiees[nom] = rho * D * D * (k[0] * n * n * D * D + k[1] * n * D * u_a + k[2] * u_a * u_a)
    return ControleNP(dict(regimes), poussees, publiees, e.X, e.Y, e.N,
                      (1.0 - t_P) * (T_bd + T_td), (1.0 - t_P) * (T_bd - T_td) * y_P,
                      (1.0 - t_P) * (publiees["babord"] - publiees["tribord"]) * y_P)


# --- Propulseur latéral --------------------------------------------------------------------------------
@dataclass
class PointReduction:
    Fn: float
    X: float                  # N, efforts du module propulseurs_lateraux, ordre +1 établi, route droite
    Y: float
    N: float
    X_ordre_negatif: float    # N, même point, ordre −1 (information)


@dataclass
class EssaiPropulseur:
    nom: str
    indice: int                           # dans [[propulseurs]]
    x_attendu: float                      # m, x′ publié·Lpp
    T_attendue: float                     # N, poussée maximale de référence (choix d'ETDEL, references.py)
    rotation: Enregistrement              # à l'arrêt, ordre +1 à t = 0
    temps_montee: float | None            # s pour que l'ordre réel atteigne 0,999
    X0: float = math.nan                  # efforts au repos, ordre +1 établi (N, N·m)
    Y0: float = math.nan
    N0: float = math.nan
    Y_moitie: float = math.nan            # ordre +0,5 établi
    Y_oppose: float = math.nan            # ordre −1 établi
    N_oppose: float = math.nan
    v_point0: float = math.nan            # accélérations au repos, ordre +1 établi (tous modules)
    r_point0: float = math.nan
    v_point0_attendu: float = math.nan    # solution des équations du mouvement au repos (§ 5.2), données publiées
    r_point0_attendu: float = math.nan
    reduction: list[PointReduction] = field(default_factory=list)

    @property
    def r_60(self) -> float:
        """Vitesse de rotation (rad/s) au bout de l'enregistrement (60 s)."""
        return float(self.rotation.nu[-1, 5])


def accelerations_au_repos(Y: float, N: float, donnees: references.DonneesFerry, rho: float) -> tuple[float, float]:
    """v̇ et ṙ au repos sous un effort latéral Y et un moment N (u = v = r = 0, tous les efforts de vitesse nuls).

    Équations du § 5.2 au repos : (m + m_y)·v̇ + m·x_G·ṙ = Y ; m·x_G·v̇ + (I_zG + m·x_G² + J_z)·ṙ = N, avec m = ρ∇,
    m_y et J_z du jeu B (2021, Tableau 3, BEM), I_zG = m·(k_zz·L)², k_zz/L = 0,25 (2021, § 5.1).
    """
    L, d = donnees.Lpp, donnees.d
    m = rho * donnees.volume
    m_y = references.M_Y_PRIME_FERRY * 0.5 * rho * L * L * d
    J_z = references.J_Z_PRIME_FERRY * 0.5 * rho * L ** 4 * d
    I_zG = m * (references.K_ZZ_FERRY * L) ** 2
    a11, a12, a22 = m + m_y, m * donnees.x_G, I_zG + m * donnees.x_G ** 2 + J_z
    det = a11 * a22 - a12 * a12
    return (Y * a22 - a12 * N) / det, (a11 * N - a12 * Y) / det


def essai_propulseur(modele: ModeleNavire, helices: tuple[str, ...], nom: str, indice: int,
                     donnees: references.DonneesFerry, Lpp: float, env: EnvironnementLocal | None = None,
                     dt: float = PAS_NOMINAL, duree: float = 60.0,
                     nombres_de_Froude: tuple[float, ...] = (0.05, 0.1, 0.2), regime_par_vitesse: float = 0.0
                     ) -> EssaiPropulseur:
    """Propulseur latéral `nom` : à l'arrêt (hélices stoppées, barre 0), puis en route droite à plusieurs Fn.

    `regime_par_vitesse` (tr/s par m/s) : régime des hélices en route droite à U (U·regime_par_vitesse), pour que
    les hélices tournent comme en route ; seuls les efforts du module propulseurs_lateraux sont lus.
    """
    env = env or EnvironnementLocal()
    ordre_nom = f"propulseur_{nom}"
    stop = {"barre": 0.0, **ordres_regime(helices, 0.0)}
    repos = modele.etat_initial()
    rec = simuler_programme(modele, repos, [(0.0, {**stop, ordre_nom: 1.0})], duree, dt, env,
                            essai=f"propulseur {nom} à l'arrêt")
    reel = rec.actionneur(ordre_nom)
    atteint = np.flatnonzero(reel >= 0.999)
    resultat = EssaiPropulseur(nom, indice, references.X_PRIME_ETRAVE * Lpp, references.POUSSEE_ETRAVE_N, rec,
                               None if atteint.size == 0 else float(rec.t[atteint[0]]))

    def au_repos(ordre: float):
        cmd = Commandes({**stop, ordre_nom: ordre})
        etat = etablir_actionneurs(modele, repos, cmd, env, dt)
        efforts, ctx = efforts_par_module(modele, etat, cmd, env)
        return efforts[MODULE_PROPULSEURS], etat, cmd

    e, etat, cmd = au_repos(1.0)
    resultat.X0, resultat.Y0, resultat.N0 = e.X, e.Y, e.N
    derivee, _ = evaluer(modele, etat, cmd, env)
    resultat.v_point0, resultat.r_point0 = float(derivee[7]), float(derivee[11])
    resultat.v_point0_attendu, resultat.r_point0_attendu = accelerations_au_repos(
        resultat.T_attendue, resultat.T_attendue * resultat.x_attendu, donnees, env.masse_volumique_eau)
    resultat.Y_moitie = au_repos(0.5)[0].Y
    e_oppose = au_repos(-1.0)[0]
    resultat.Y_oppose, resultat.N_oppose = e_oppose.Y, e_oppose.N

    for Fn in nombres_de_Froude:
        U = Fn * math.sqrt(G_NORMALE * Lpp)
        en_route = modele.etat_initial(nu=(U, 0.0, 0.0, 0.0, 0.0, 0.0))
        valeurs = []
        for ordre in (1.0, -1.0):
            cmd = Commandes({"barre": 0.0, **ordres_regime(helices, U * regime_par_vitesse), ordre_nom: ordre})
            etat = etablir_actionneurs(modele, en_route, cmd, env, dt)
            valeurs.append(efforts_par_module(modele, etat, cmd, env)[0][MODULE_PROPULSEURS])
        resultat.reduction.append(PointReduction(Fn, valeurs[0].X, valeurs[0].Y, valeurs[0].N, valeurs[1].X))
    return resultat


# --- Safrans séparés et safran unique équivalent (contrat 0.6.0, § 2.1 ; essai E0) ---------------------------
# Coefficients d'interaction du safran unique équivalent d'Okuda et al. 2021 (Tableau 3), tels que les porte la section
# [safran_equivalent] du format 0.5.0 ; le modèle à safrans séparés du contrat 0.6.0 les applique safran par safran
# (fiche Côte d'Opale § 4.3 b) et doit redonner l'ESR quand les deux bords sont égaux.
CLES_INTERACTION = ("t_R", "gamma_R", "epsilon", "kappa", "f_alpha", "eta", "l_R_prime", "x_R_prime")
CLE_SECTION_ESR = "safran_equivalent"


def _emplacements(donnees: dict, critere) -> list[tuple[str, int | None]]:
    """Emplacements (section, indice dans une liste de tables ou None) des tables de premier niveau qui vérifient
    `critere(table)`."""
    trouves: list[tuple[str, int | None]] = []
    for nom, valeur in donnees.items():
        if isinstance(valeur, dict) and critere(valeur):
            trouves.append((nom, None))
        elif isinstance(valeur, list):
            trouves += [(nom, i) for i, t in enumerate(valeur) if isinstance(t, dict) and critere(t)]
    return trouves


def symetriser_helices(donnees: dict) -> dict:
    """Copie d'un navire à deux hélices nommées où les deux hélices ont la même courbe K_T(J) (moyenne des
    coefficients k_0, k_1, k_2 des deux bords) : les deux bords deviennent égaux en route droite (β_P = 0, r = 0), le
    sillage gaussien étant symétrique (β_Pmax opposés). Réglage d'essai, sans valeur physique propre."""
    d = copy.deepcopy(donnees)
    helices = d["helices"]
    if len(helices) != 2:
        raise ValueError("deux hélices attendues")
    for cle in ("k_0", "k_1", "k_2"):
        moyenne = 0.5 * (float(helices[0][cle]) + float(helices[1][cle]))
        helices[0][cle] = helices[1][cle] = moyenne
    return d


def safrans_separes_depuis_esr(donnees: dict, gabarit: dict) -> dict:
    """Copie d'un navire à safran unique équivalent ([safran_equivalent], format 0.5.0) passée au modèle à safrans
    séparés du contrat 0.6.0 (§ 2.1), mêmes coefficients, au format du navire `gabarit` (navire.toml lu du premier navire
    à safrans séparés, le ferry classe E-Flexer), dont seule la structure est lue :

    - chaque [[safrans]] reçoit son `nom` (« babord » si y_R < 0, « tribord » sinon ; y_R = y_P de son hélice) ;
    - `modele = "separes"` est placé où le gabarit le place (dans chaque [[safrans]], ou dans une section) ;
    - les coefficients de [safran_equivalent] vont où le gabarit range ses coefficients d'interaction (section de même
      nom ou autre, ou chaque [[safrans]]) ; la section [safran_equivalent] disparaît si le gabarit n'en a pas ;
    - volet (fiche § 4.3 c) : si le gabarit déclare les clés du volet dans ses [[safrans]], elles sont reprises avec
      un volet sans effet (volet_tau_eff = 0, volet_k_F = 0) et un angle de décrochage de 90° (sin(min(|α|, 90°)) =
      sin|α| : pas de décrochage, comme l'ESR) ; les autres clés propres au gabarit ne sont pas inventées.

    ValueError si le gabarit ne montre pas où vont `modele = "separes"` et les coefficients d'interaction.
    """
    d = copy.deepcopy(donnees)
    if CLE_SECTION_ESR not in d:
        raise ValueError(f"navire sans section [{CLE_SECTION_ESR}]")
    esr = d.pop(CLE_SECTION_ESR)
    lieux_modele = _emplacements(gabarit, lambda t: t.get("modele") == "separes")
    lieux_coef = _emplacements(gabarit, lambda t: all(c in t for c in ("t_R", "gamma_R", "epsilon", "kappa")))
    if not lieux_modele:
        raise ValueError("gabarit : aucune table ne porte modele = \"separes\" (contrat 0.6.0 § 2.1)")
    if not lieux_coef:
        raise ValueError("gabarit : coefficients d'interaction (t_R, gamma_R, epsilon, kappa) introuvables")
    safrans = d["safrans"]
    for s in safrans:
        s["nom"] = "babord" if float(s["y_R"]) < 0.0 else "tribord"
    # Coefficients d'interaction.
    sections = {nom for nom, i in lieux_coef if i is None}
    if sections:
        for nom in sections:
            d[nom] = {**dict(d.get(nom, {})), **esr}
    if any(nom == "safrans" and i is not None for nom, i in lieux_coef):
        for s in safrans:
            s.update(esr)
    # Clé modele.
    for nom, i in lieux_modele:
        if i is None:
            d.setdefault(nom, {})["modele"] = "separes"
        elif nom == "safrans":
            for s in safrans:
                s["modele"] = "separes"
        else:
            raise ValueError(f"gabarit : modele = \"separes\" dans [[{nom}]], emplacement non prévu")
    # Volet sans effet, si le gabarit en déclare un.
    cles_gabarit = set().union(*(set(t) for t in gabarit.get("safrans", []) if isinstance(t, dict)))
    neutres = {"volet_tau_eff": 0.0, "volet_k_F": 0.0, "alpha_decrochage_deg": 90.0}
    for s in safrans:
        for cle in sorted(cles_gabarit):
            if cle in neutres:
                s[cle] = neutres[cle]
            elif cle.startswith("volet_") and cle not in s:
                s[cle] = gabarit["safrans"][0][cle]       # sans effet quand volet_tau_eff = volet_k_F = 0
    return d
