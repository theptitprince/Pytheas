# ETDEL © 2026 — contrôle de la marée du monde contre les marégraphes anglais de la Manche (Environment Agency)
"""Compare le modèle (maree/VE et maree/ME, évaluateur de Monde) aux hauteurs mesurées par six marégraphes de la côte anglaise.

    python -m outils.monde_socle.maree_angleterre_controle

Lit sources\\telechargements\\ea_maregraphes_manche (API flood-monitoring de l'Environment Agency, OGL v3, mAOD, 15 min, UTC)
et écrit le tableau sur la sortie standard et les figures dans captures\\maree_angleterre\\ (jamais publiées). Ne modifie rien du modèle.

Méthode (ESTIME : choix de l'outil, seuils compris) :
- Temps : la PM de Brest de chaque journée (origine des temps du modèle) est calée par moindres carrés sur toute la courbe de la
  journée (2 cycles de 12 h 25, part lente ôtée, niveau moyen ôté) du marégraphe HAROPA du Havre embouchure (déjà téléchargé pour la
  Seine), décalage de ±90 min au pas de 1 min, à partir du calage de maree_cours_eau.calage (phase de la fondamentale) : écart donné.
  L'écart de PM des stations est donc relatif à ce calage, commun à tous les ports.
- Phase par station : décalage temporel (modèle − mesure, + : modèle en retard) qui minimise l'écart quadratique sur la même fenêtre
  (±90 min, pas de 1 min, niveaux moyens ôtés), et gain ajusté (amplitude du modèle / mesure au meilleur décalage), à côté de
  l'écart d'heure des PM.
- Coefficient : celui du SHOM pour la journée (moyenne des deux PM de Brest : VE 95 et 98, ME 47 et 48, maree.info).
- Hauteurs : la part lente (pente et onde de 24 h 50, maree_cours_eau.ajuster) est ôtée de la mesure, comme pour la Seine ; le
  zéro (ODN contre niveau moyen) est le niveau moyen de la journée : écart moyen modèle − mesure, donné à part et retiré des
  hauteurs de PM et de BM.
- Extrêmes : zigzag à seuil SEUIL_M sur la série (mesure à 15 min, modèle à 1 min), sommet par parabole ; chaque extrême mesuré
  est apparié au plus proche extrême modèle de même sens à moins de 3 h. Série : la fenêtre de 2 cycles de 12 h 25 depuis t0 (où la part lente est ajustée) et MARGE_S de part et d'autre.
- Marnage : PM − BM de la paire consécutive (BM suivant la PM, sinon précédent).
"""

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from maree import evaluation
from outils.chemins import RACINE, SOURCES
from outils.monde_socle import maree_cours_eau as mc
from pytheas.commun import geo

DOSSIER = SOURCES / "telechargements" / "ea_maregraphes_manche"
SORTIE = next(p for p in RACINE.parents if (p / "captures").is_dir()) / "captures" / "maree_angleterre"
STATIONS = {"Plymouth": "plymouth", "Weymouth": "weymouth", "Bournemouth": "bournemouth", "Portsmouth": "portsmouth",
            "Newhaven": "newhaven", "Dover": "dover"}
JOURS = {"VE": ("2026-10-26", "2026-10-27"), "ME": ("2026-11-03", "2026-11-04")}
COEF_SHOM = {"VE": 96.5, "ME": 47.5}   # moyenne des deux PM de Brest (journal monde_maree_seine ; maree.info)
SEUIL_M = 0.25                         # m : creux ou bosse plus petit que cela n'est pas une extrême (PM double)
MARGE_S = 3 * 3600.0
APPARIEMENT_S = 3 * 3600.0


def lire(station: str, regime: str):
    """(t UTC en s, hauteur en mAOD, lat, lon, contrôles) d'une station sur les deux jours d'un régime."""
    t, h = [], []
    for jour in JOURS[regime]:
        items = json.loads((DOSSIER / f"{station}_{jour}.json").read_text(encoding="utf-8"))["items"]
        for it in items:
            assert it["measure"].endswith("-level-tidal_level-Mean-15_min-mAOD"), it["measure"]  # unité et zéro attendus
            t.append(float(np.datetime64(it["dateTime"].rstrip("Z"), "s").astype("int64")))
            h.append(it["value"])
    o = np.argsort(t)
    return np.array(t)[o], np.array(h)[o]


def extremes(t: np.ndarray, h: np.ndarray) -> list[tuple[float, float, int]]:
    """Zigzag : liste de (temps, hauteur, +1 PM / −1 BM), sommets raffinés par parabole."""
    cand = [i for i in range(1, len(h) - 1) if (h[i] > h[i - 1] and h[i] >= h[i + 1]) or (h[i] < h[i - 1] and h[i] <= h[i + 1])]
    sel: list[int] = []
    for i in cand:
        s = 1 if h[i] > h[i - 1] else -1
        if sel and (1 if h[sel[-1]] > h[sel[-1] - 1] else -1) == s:         # même sens : garder le plus extrême
            if s * h[i] > s * h[sel[-1]]:
                sel[-1] = i
        elif not sel or abs(h[i] - h[sel[-1]]) >= SEUIL_M:
            sel.append(i)
    sorties = []
    for i in sel:
        a, b, c = h[i - 1], h[i], h[i + 1]
        d = a - 2 * b + c
        dec = 0.0 if d == 0 else 0.5 * (a - c) / d
        dec = max(-1.0, min(1.0, dec))
        sorties.append((t[i] + dec * (t[i + 1] - t[i]), b - 0.25 * (a - c) * dec, 1 if b > a else -1))
    return sorties


def modele(sc, x, y, coefficient: float, tau: np.ndarray) -> np.ndarray:
    """Hauteur du modèle (m NM) en un point, pour des heures-marée tau (s) : même formule que evaluation.maree."""
    a = evaluation.amplitudes(sc, x, y, coefficient)[0].reshape(-1)
    return np.real(a * np.exp(2j * np.pi * np.outer(tau, sc["harmoniques"]) / sc["periode_s"])).sum(1)


def phase_ls(sc, x, y, coefficient: float, pm: float, tt: np.ndarray, hm: np.ndarray):
    """Décalage s (min, +: modèle en retard), gain et rms (m) minimisant l'écart quadratique modèle(t − s) − mesure, niveaux moyens ôtés."""
    y0 = hm - hm.mean()
    meilleur = None
    for dec in range(-90, 91):
        mod = modele(sc, x, y, coefficient, tt - dec * 60.0 - pm)
        mod = mod - mod.mean()
        e = float(np.sqrt(np.mean((mod - y0) ** 2)))
        if meilleur is None or e < meilleur[2]:
            meilleur = (dec, float(mod @ y0 / (y0 @ y0)), e)
    return meilleur


def main() -> None:
    sc = evaluation.charger(RACINE / "maree")
    jours = mc.calage(sc)["jours"]
    t_h, h_h, lat_h, lon_h = mc.mf.serie(mc.mf.REFERENCE)                    # Le Havre embouchure, HAROPA (Hub'Eau)
    xh, yh = geo.geo_vers_monde(np.array([lat_h]), np.array([lon_h]))
    shom = {"VE": float(np.datetime64("2026-10-26T03:47:00", "s").astype("int64"))}   # PM de Brest du SHOM (journal monde_maree_seine) ; ME inconnue
    for regime, j in jours.items():
        b, _, _, c = mc.ajuster(t_h, h_h, j["t0"])
        m = (t_h >= j["t0"]) & (t_h < j["t0"] + 2 * mc.PERIODE)
        dec, gain, rms = phase_ls(sc, xh, yh, COEF_SHOM[regime], j["pm_brest"], t_h[m], h_h[m] - mc.lente(c, t_h[m] - j["t0"]))
        ancien = j["pm_brest"]
        j["pm_brest"] = ancien + dec * 60.0
        ref = f" ; SHOM {(shom[regime] - j['pm_brest']) / 60:+.0f} min" if regime in shom else ""
        print(f"Calage {regime} : PM de Brest {np.datetime64(int(j['pm_brest']), 's')} UTC, {dec:+d} min sur le calage de la Seine, gain {gain:.3f}, rms {100 * rms:.1f} cm au Havre{ref}")
    SORTIE.mkdir(parents=True, exist_ok=True)
    lignes, resume = [], {}
    fig_all, axes = plt.subplots(len(STATIONS), 2, figsize=(14, 3 * len(STATIONS)), sharex="col")
    for k, (nom, f) in enumerate(STATIONS.items()):
        for col, regime in enumerate(("VE", "ME")):
            t, h = lire(f, regime)
            j = jours[regime]
            t0 = j["t0"]
            pas = np.diff(t)
            m = (t >= t0 - MARGE_S) & (t < t0 + 2 * mc.PERIODE + MARGE_S)   # fenêtre de 24 h 50 et 3 h de part et d'autre : plus d'extrêmes, part lente peu prolongée
            tt, hh = t[m], h[m]
            trou = np.diff(tt).max() / 60
            fiche = json.loads((DOSSIER / f"{f}_{JOURS[regime][0]}.json").read_text(encoding="utf-8"))
            if not (pas == 900).all():
                print(f"  {nom} {regime} : pas de temps non constant, {sorted(set(pas))[:5]} s ; plus grand trou de la fenêtre {trou:.0f} min")
            # part lente de la mesure, comme pour la Seine
            _, _, _, c = mc.ajuster(np.repeat(t, 3), np.repeat(h, 3), t0)  # ajuster compte des mesures de 5 min : chacune des nôtres, de 15 min, trois fois (mêmes moindres carrés)
            hm = hh - mc.lente(c, tt - t0)
            # modèle
            lat, lon = {"Plymouth": (50.368401, -4.185217), "Weymouth": (50.608501, -2.447945), "Bournemouth": (50.714331, -1.874873),
                        "Portsmouth": (50.80229, -1.11119), "Newhaven": (50.781775, 0.057004), "Dover": (51.114372, 1.322641)}[nom]
            x, y = geo.geo_vers_monde(np.array([lat]), np.array([lon]))
            ts = np.arange(tt[0], tt[-1] + 1, 60.0)
            a = evaluation.amplitudes(sc, x, y, COEF_SHOM[regime])[0].reshape(-1)        # hauteur, harmoniques 1 à 6 (même formule que evaluation.maree)
            hmod = np.real(a * np.exp(2j * np.pi * np.outer(ts - j["pm_brest"], sc["harmoniques"]) / sc["periode_s"])).sum(1)
            ecart_moyen = float(np.mean(np.interp(tt, ts, hmod) - hm))
            dls, gain, rms_ls = phase_ls(sc, x, y, COEF_SHOM[regime], j["pm_brest"], tt, hm)
            em = extremes(tt, hm)
            eo = extremes(ts, hmod)
            paires = []
            for te, he, s in em:
                cand = [(abs(a - te), a, b) for a, b, ss in eo if ss == s and abs(a - te) <= APPARIEMENT_S]
                if cand:
                    _, a, b = min(cand)
                    paires.append((te, he, s, a, b))
            d_pm = [(a - te) / 60 for te, he, s, a, b in paires if s == 1]
            e_pm = [b - he - ecart_moyen for te, he, s, a, b in paires if s == 1]
            e_bm = [b - he - ecart_moyen for te, he, s, a, b in paires if s == -1]
            d_bm = [(a - te) / 60 for te, he, s, a, b in paires if s == -1]
            # marnage : PM avec le BM le plus proche en temps dans la mesure
            e_mar, mar_mes = [], []
            for te, he, s, a, b in paires:
                if s == 1:
                    autres = [(abs(t2 - te), he2, b2) for t2, he2, s2, a2, b2 in paires if s2 == -1]
                    if autres:
                        _, he2, b2 = min(autres)
                        e_mar.append((b - b2) - (he - he2))
                        mar_mes.append(he - he2)
            mar_moy = float(np.mean(mar_mes)) if mar_mes else float("nan")
            r = dict(station=nom, regime=regime, n_pm=len(d_pm), n_bm=len(d_bm),
                     dh_pm=float(np.mean(d_pm)), dh_pm_max=float(np.max(np.abs(d_pm), initial=0.0)), dh_bm=float(np.mean(d_bm)),
                     mar_cm=100 * float(np.mean(e_mar)), mar_pct=100 * float(np.mean(e_mar)) / mar_moy, marnage=mar_moy,
                     pm_cm=100 * float(np.mean(e_pm)), bm_cm=100 * float(np.mean(e_bm)), zero=ecart_moyen,
                     dls=dls, gain=gain, rms=100 * rms_ls, trou_min=trou, lente_cm=100 * float(np.abs(mc.lente(c, tt - t0)).max()))
            lignes.append(r)
            ax = axes[k, col]
            ax.plot((tt - t0) / 3600, hm, "k.-", ms=3, lw=0.8, label="mesure (part lente ôtée)")
            ax.plot((ts - t0) / 3600, hmod - ecart_moyen, "r-", lw=1, label=f"modèle (écart moyen {ecart_moyen:+.2f} m ôté)")
            ax.set_title(f"{nom} {regime} coef. {COEF_SHOM[regime]:g} : PM {r['dh_pm']:+.0f} min, décalage {dls:+d} min, gain {gain:.2f}, marnage {r['mar_cm']:+.0f} cm", fontsize=8)
            ax.grid(alpha=.3)
            ax.legend(fontsize=7, loc="upper right")
            ax.set_ylabel("m")
            if k == len(STATIONS) - 1:
                ax.set_xlabel("heures depuis 00 h UTC du jour")
        # figure par station
        fs, a2 = plt.subplots(1, 2, figsize=(11, 3.4))
        for col, regime in enumerate(("VE", "ME")):
            a2[col].set_title(f"{nom} {regime}")
        plt.close(fs)
    fig_all.tight_layout()
    fig_all.savefig(SORTIE / "00_planche.png", dpi=110)
    plt.close(fig_all)
    # figures par station : réutilise la planche découpée par lignes
    for k, (nom, f) in enumerate(STATIONS.items()):
        fs, ax2 = plt.subplots(1, 2, figsize=(12, 3.6))
        for col, regime in enumerate(("VE", "ME")):
            a = axes[k, col]
            for ligne in a.get_lines():
                ax2[col].plot(ligne.get_xdata(), ligne.get_ydata(), ligne.get_color(), lw=ligne.get_linewidth(), ms=ligne.get_markersize(), marker=ligne.get_marker(), label=ligne.get_label())
            ax2[col].set_title(a.get_title(), fontsize=9)
            ax2[col].grid(alpha=.3)
            ax2[col].legend(fontsize=7)
        fs.tight_layout()
        fs.savefig(SORTIE / f"{k + 1:02d}_{f}.png", dpi=110)
        plt.close(fs)
    print(f"{'station':12s} {'rég':3s} {'nPM':>3s} {'PM min':>7s} {'(max)':>6s} {'BM min':>7s} {'marn m':>6s} {'écart cm':>8s} {'%':>6s} {'PM cm':>6s} {'BM cm':>6s} {'zéro m':>7s} {'lente cm':>8s} {'LS min':>6s} {'gain':>5s} {'rms cm':>6s}")
    for r in lignes:
        print(f"{r['station']:12s} {r['regime']:3s} {r['n_pm']:3d} {r['dh_pm']:+7.1f} {r['dh_pm_max']:6.1f} {r['dh_bm']:+7.1f} {r['marnage']:6.2f} "
              f"{r['mar_cm']:+8.1f} {r['mar_pct']:+6.1f} {r['pm_cm']:+6.1f} {r['bm_cm']:+6.1f} {r['zero']:+7.2f} {r['lente_cm']:8.1f} {r['dls']:+6d} {r['gain']:5.3f} {r['rms']:6.1f}")


if __name__ == "__main__":
    main()
