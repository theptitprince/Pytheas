# ETDEL © 2026 — contrôles d'acceptation de la marée des cours d'eau et des plans d'eau (maree_cours_eau --controle)
"""Contrôles de maree/fleuves.json et maree/plans_eau.json, lus par le moteur de Pytheas tel quel, et images dans
captures\\maree_seine\\ (jamais publiées). Appelé par `python -m outils.monde_socle.maree_cours_eau --controle`.

Le moteur est celui de la copie Pytheas qui porte le contrat (MOTEUR, lecture seule, sans fichier compilé écrit),
lancé dans un processus à part avec PYTHEAS_MAREE_ESSAI = maree/ : `MareeMonde.evaluer` aux points et instants demandés.
Contrôles (arrêt au premier échec) :
1. le moteur charge les fichiers (format, 90° de phase au plus entre nœuds) ; aux nœuds, ses valeurs sont celles de
   l'outil (synthèse des amplitudes du nœud) ;
2. à chaque station, courbe du moteur (sur l'axe, au droit de la station, au coefficient de la journée) face aux mesures
   des deux journées : heure et hauteur de PM et de BM, durée du flot, tenue du plein ; la station écartée de
   l'ajustement est prédite par interpolation ;
3. BM du coefficient 95 à Port-Jérôme (station de Petiville Saint-Léonard) face à −2,7 m NM et à l'observé ;
4. courant non nul qui se renverse en chaque nœud ;
5. PM des nœuds au coefficient 95 face à maree/PM95.f32 ;
6. canal de Caen à son niveau quelle que soit la marée, mouillage du monde sous ce niveau face à celui de la fiche ;
   écluse au plus bas à PM − 0,50 m ; masques : courant éteint.
"""

import json
import os
import subprocess
import sys

import numpy as np
import shapely

from outils.chemins import BUILD, PYTHEAS
from outils.monde_socle import maree_cours_eau as mce

MOTEUR = PYTHEAS                                 # Pytheas du même dépôt
# Monde donné au moteur : un dossier sans maree/ (il n'a pas à exister), pour que le lecteur prenne PYTHEAS_MAREE_ESSAI
# et non la marée du monde livré (Pytheas\monde\manche\maree, que maree_monde.py lirait d'abord).
MONDE_MOTEUR = BUILD / "moteur_sans_maree"
assert not (MONDE_MOTEUR / "maree" / "VE.json").exists(), MONDE_MOTEUR
ZH_ZONE = -4.79                                  # m NM : ZH de la zone (Le Havre, § 7.3.4) ; surélévation seule
TOLERANCE_NOEUD = 2e-4                           # m, m/s : arrondi des amplitudes au 1e-5 dans le JSON, sept termes
PORT_JEROME = "Petiville Saint-Léonard"
PENTE_NM = 0.08                                  # m : écart admis du mouillage d'un bief (pente du NM en IGN69, ESTIME)
BM_PORT_JEROME = -2.7                            # m NM : ordre de grandeur attendu (tâche monde_maree_seine)

_SCRIPT = r"""
import json, os, sys
sys.dont_write_bytecode = True
import numpy as np
from pytheas.serveur.environnement import maree_monde as mm
class Zone:
    cote_terre = 0.0
    paquet = {"dossier": sys.argv[1]}
    verticale = {"zh": float(sys.argv[2])}
    maree_forcee = False
q = json.load(sys.stdin)
if "reperer" in q:                    # couloir des cours d'eau : points dedans (Fleuve.reperer)
    from pytheas.commun.maree import Fleuve
    doc = json.load(open(q["reperer"], encoding="utf-8"))
    dedans = np.zeros(len(q["x"]), bool)
    for f in doc["fleuves"]:
        fl = Fleuve.depuis_dict(f, doc["harmoniques"], (45.0, 95.0), 95.0)
        dedans |= fl.reperer(np.array(q["x"]), np.array(q["y"]))[0]
    json.dump(dedans.tolist(), sys.stdout)
    sys.exit(0)
sortie = []
for c in q["coefficients"]:
    modele = mm.maree_monde(Zone(), 0.0, {"maree_coefficient": c})
    x, y = np.array(q["x"]), np.array(q["y"])
    res = [modele.evaluer(t, y, x) for t in q["t"]]
    sortie.append({"h": [r[0].tolist() for r in res], "n": [r[1].tolist() for r in res], "e": [r[2].tolist() for r in res]})
json.dump(sortie, sys.stdout)
"""


def moteur(x, y, t, coefficients, reperer: bool = False):
    """Évaluation par le moteur : par coefficient, h, n (courant vers le Nord grille), e : (instants, points) ; avec
    `reperer`, les points dans le couloir d'un cours d'eau."""
    env = os.environ | {"PYTHEAS_MAREE_ESSAI": str(mce.DOSSIER), "PYTHONPATH": str(MOTEUR),
                        "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"}
    q = json.dumps({"x": list(map(float, x)), "y": list(map(float, y)), "t": list(map(float, t)),
                    "coefficients": list(map(float, coefficients))}
                   | ({"reperer": str(mce.DOSSIER / "fleuves.json")} if reperer else {}))
    p = subprocess.run([sys.executable, "-B", "-c", _SCRIPT, str(MONDE_MOTEUR), str(ZH_ZONE)], input=q,
                       capture_output=True, text=True, env=env, cwd=str(mce.DOSSIER), encoding="utf-8")
    assert p.returncode == 0, f"moteur : {p.stderr[-2000:]}"
    if reperer:
        return np.array(json.loads(p.stdout), bool)
    return [{k: np.array(v) for k, v in d.items()} for d in json.loads(p.stdout)]


def ok(condition, libelle: str) -> None:
    assert condition, libelle
    print("  ok :", libelle)


def extremes(t, h):
    """(heure, hauteur) de la PM et de la BM d'une courbe sur un cycle ; durée du flot (BM → PM) ; tenue du plein
    (temps à moins de 10 cm de la PM)."""
    i, j = int(np.argmax(h)), int(np.argmin(h))
    flot = (t[i] - t[j]) % mce.PERIODE
    plein = float(np.sum(h > h[i] - 0.10) * (t[1] - t[0]))
    return t[i], h[i], t[j], h[j], flot, plein


def decale(dt: float) -> float:
    """Écart de deux heures d'un même cycle, ramené dans [−période/2, période/2[."""
    return (dt + mce.PERIODE / 2) % mce.PERIODE - mce.PERIODE / 2


def controler(r: dict, octets) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    mce.CAPTURES.mkdir(parents=True, exist_ok=True)
    print("Contrôles de la marée des cours d'eau et des plans d'eau")
    ok(len(octets) == 2, "deux passes : fleuves.json et plans_eau.json aux mêmes octets")
    cal = r["calage"]
    ligne = r["ligne"]
    tau = np.arange(0.0, mce.PERIODE, mce.PAS_TAU)

    # 1. Le moteur aux nœuds, face à l'outil.
    xn, yn = r["xy"].T
    ev = moteur(xn, yn, tau, (45.0, 95.0))
    ecart = 0.0
    for d, regime in zip(ev, ("ME", "VE")):
        h = mce.synthese(r["regimes"][regime]["hauteur"], tau).T
        u = mce.synthese(r["regimes"][regime]["courant"], tau).T
        le_long = d["e"] * r["tangente"][:, 0] + d["n"] * r["tangente"][:, 1]
        # Premier nœud : la grille entière (raccord, poids 0) ; le nœud n'en porte que la composante le long de l'axe.
        ecart = max(ecart, np.abs(d["h"] - h).max(), np.abs(le_long - u).max(),
                    np.abs(d["e"] - u * r["tangente"][:, 0])[:, 1:].max(), np.abs(d["n"] - u * r["tangente"][:, 1])[:, 1:].max())
    ok(ecart < TOLERANCE_NOEUD, f"moteur de Pytheas ({MOTEUR.name}) : fichiers chargés (format, phase entre nœuds) ; "
                                f"aux {len(xn)} nœuds, hauteur et courant de l'outil à {ecart:.1e} près (VE et ME, "
                                f"cycle au pas de {mce.PAS_TAU:.0f} s)")

    # 1 bis. Couloir : toute l'eau du fleuve dans le monde y est (sinon la grille : marée de Honfleur à plat, courant
    # nul) ; eau des maîtres prise dans le couloir sans être du fleuve, listée.
    x, y, z = mce.fonds_25()
    zone = shapely.union_all([*mce.mf.eau_seine().values(),
                              shapely.buffer(mce._morceau(ligne, 0.0, r["s_fermeture"]), mce.LARGEUR_ESTUAIRE)])
    pres = shapely.contains_xy(zone, x, y)
    x, y, z = x[pres], y[pres], z[pres]
    eau = z < mce.evaluation.surface("PM95", x, y)
    s_eau = shapely.line_locate_point(ligne, shapely.points(x[eau], y[eau]))
    garde = (s_eau > 1.0) & (s_eau <= r["s_noeuds"][-1])
    dedans = moteur(x[eau][garde], y[eau][garde], [0.0], (95.0,), reperer=True)
    ok(dedans.all(), f"couloir de la Seine (Fleuve.reperer du moteur) : les {dedans.size} mailles de 25 m en eau du "
                     f"fleuve dans le monde y sont" + ("" if dedans.all() else f" ; {(~dedans).sum()} dehors"))
    couloir = shapely.union_all([shapely.buffer(shapely.LineString(r["xy"][k:k + 2]), float(max(r["demi_largeur"][k:k + 2])))
                                 for k in range(len(r["xy"]) - 1)])
    autre = shapely.difference(shapely.intersection(shapely.union_all([mce.eau_maitre(n) for n in mce.maitres()]),
                                                    couloir), zone)
    print(f"  eau des maîtres dans le couloir hors de l'eau du fleuve : {autre.area / 1e4:.1f} ha"
          + "".join(f" ; {g.area / 1e4:.1f} ha vers {g.centroid.x:.0f} / {g.centroid.y:.0f}"
                    for g in sorted(shapely.get_parts(autre), key=lambda g: -g.area)[:4] if g.area > 1e3))

    # 2. Stations : moteur au droit de la station, au coefficient de la journée, face aux mesures.
    noms = list(mce.STATIONS)
    s_st = np.array([ligne.project(shapely.Point(cal["stations"][n]["xy"])) for n in noms])
    pts = shapely.get_coordinates(shapely.line_interpolate_point(ligne, s_st))
    lignes, figures = [], {}
    dans = [k for k, s in enumerate(s_st) if s <= r["s_noeuds"][-1]]
    print(f"  stations hors de la partie simulée (non comparées, hors du couloir) : "
          f"{', '.join(n for k, n in enumerate(noms) if k not in dans)}")
    for regime, j in cal["jours"].items():
        t_obs = np.arange(0.0, 2 * mce.PERIODE, 300.0)
        d = moteur(pts[:, 0], pts[:, 1], t_obs - j["d"], (j["coefficient"],))[0]
        fig, axs = plt.subplots(-(-len(dans) // 3), 3, figsize=(16, 4 * -(-len(dans) // 3)), sharex=True, squeeze=False)
        for k in dans:
            nom = noms[k]
            st = cal["stations"][nom]
            t, h = st["t"] - j["t0"], st["h"]
            m = (t >= 0) & (t < 2 * mce.PERIODE)
            # Mesure moins la part lente de la station (surcote, onde de 24 h 50), relative au niveau moyen de Le Havre
            # embouchure du jour ; la mesure brute est aussi comparée.
            brute = h[m] - j["b_ref"][0].real
            obs = brute - mce.lente(st["jours"][regime]["lente"], t[m])
            pred = d["h"][:, k]
            ecarts = obs - np.interp(t[m], t_obs, pred)
            ecarts_bruts = brute - np.interp(t[m], t_obs, pred)
            tp, hp, tb, hb, flot, plein = extremes(t_obs[:149], pred[:149])
            to, ho, tbo, hbo, floto, pleino = extremes(t[m][t[m] < mce.PERIODE], obs[t[m] < mce.PERIODE])
            lignes.append(f"    {regime} {nom:24s}{' (écartée)' if nom == mce.ECARTEE else '':10s} résidu "
                          f"{np.sqrt(np.mean(ecarts ** 2)):.3f} m (brut {np.sqrt(np.mean(ecarts_bruts ** 2)):.3f}) ; PM "
                          f"{decale(tp - to) / 60:+5.0f} min {hp - ho:+.2f} m ; "
                          f"BM {decale(tb - tbo) / 60:+5.0f} min {hb - hbo:+.2f} m ; flot {flot / 60:.0f} min "
                          f"(obs. {floto / 60:.0f}) ; plein à 10 cm {plein / 60:.0f} min (obs. {pleino / 60:.0f})")
            if nom == mce.ECARTEE:
                r.setdefault("ecartee", {})[regime] = float(np.sqrt(np.mean(ecarts ** 2)))
            if nom == PORT_JEROME and regime == "VE":
                r["bm_obs_pj"] = float(np.min(h[m]) - mce.NM_HUBEAU)
            ax = axs.ravel()[dans.index(k)]
            ax.plot(t[m] / 3600, brute, ".", ms=1.5, color="tab:gray", label="Hub'Eau, brut")
            ax.plot(t[m] / 3600, obs, ".", ms=2, color="tab:blue", label="Hub'Eau, part lente ôtée")
            ax.plot(t_obs / 3600, pred, "-", color="tab:red" if nom == mce.ECARTEE else "k", label="moteur")
            ax.set_title(f"{nom}{' — écartée, interpolée' if nom == mce.ECARTEE else ''} (s = {s_st[k] / 1000:.1f} km)",
                         fontsize=9)
            ax.grid(alpha=0.3)
        axs.ravel()[0].legend(fontsize=8)
        for ax in axs.ravel()[len(dans):]:
            ax.axis("off")
        fig.suptitle(f"Seine, journée {regime} du {mce.JOURNEES[regime]['debut'][:16]} UTC (coefficient de la grille {j['coefficient']:.1f}, SHOM "
                     f"{'/'.join(map(str, mce.JOURNEES[regime]['shom']))}) : hauteur (m, rapportée au niveau moyen de "
                     "Le Havre embouchure du jour) en heures depuis le début de la journée", fontsize=10)
        fig.tight_layout()
        figures[regime] = fig
        fig.savefig(mce.CAPTURES / f"01_stations_{regime}.png", dpi=90)
        plt.close(fig)
    print("  stations (moteur face aux mesures ; PM, BM : moteur moins observé) :")
    print("\n".join(lignes))
    ok(max(r["ecartee"].values()) < 0.25, f"{mce.ECARTEE}, écartée de l'ajustement, prédite par interpolation : résidu "
                                          f"VE {r['ecartee']['VE']:.3f} m, ME {r['ecartee']['ME']:.3f} m (moins de 25 cm)")

    # 3. BM du coefficient 95 à Port-Jérôme.
    k = noms.index(PORT_JEROME)
    d95 = moteur(pts[k:k + 1, 0], pts[k:k + 1, 1], tau, (95.0,))[0]
    bm = float(d95["h"].min())
    ok(abs(bm - BM_PORT_JEROME) < 0.6, f"BM du coefficient 95 à Port-Jérôme ({PORT_JEROME}) {bm:+.2f} m NM ; attendu vers "
                                       f"{BM_PORT_JEROME:+.1f} ; plus basse mesure du 26/10 {r['bm_obs_pj']:+.2f} m NM "
                                       f"(zéro Hub'Eau − {mce.NM_HUBEAU} m)")

    # 4. Courant le long de l'axe qui se renverse ; images.
    fig, axs = plt.subplots(2, 2, figsize=(16, 10))
    for col, (d, regime) in enumerate(zip(ev, ("ME", "VE"))):
        u = d["e"] * r["tangente"][:, 0] + d["n"] * r["tangente"][:, 1]
        flot, jusant = u.max(0), u.min(0)
        ok(np.all(flot > 0.05) and np.all(jusant < -0.05),
           f"{regime} : courant qui se renverse en chaque nœud (flot {flot.min():.2f} à {flot.max():.2f} m/s, jusant "
           f"{-jusant.max():.2f} à {-jusant.min():.2f} m/s)")
        for ligne_ax, (valeur, titre, carte) in enumerate(((d["h"], "hauteur (m NM)", "viridis"),
                                                            (u, "courant le long de l'axe, + vers l'amont (m/s)",
                                                             "RdBu_r"))):
            ax = axs[ligne_ax, col]
            lim = np.abs(valeur).max() if carte == "RdBu_r" else None
            im = ax.pcolormesh(r["s_noeuds"] / 1000, tau / 3600, valeur, cmap=carte, shading="nearest",
                               vmin=-lim if lim else None, vmax=lim)
            fig.colorbar(im, ax=ax)
            ax.set_title(f"{regime} (coefficient {mce.COEFFICIENTS[regime]:.0f}) : {titre}")
            ax.set_xlabel("abscisse sur l'axe depuis le premier nœud (km)")
            ax.set_ylabel("heure-marée depuis la PM de Brest (h)")
            for nom, s in r["s_stations"].items():
                if s <= r["s_noeuds"][-1]:
                    ax.axvline(s / 1000, color="k", lw=0.4)
    fig.tight_layout()
    fig.savefig(mce.CAPTURES / "02_axe_hauteur_courant.png", dpi=90)
    plt.close(fig)

    # 5. PM du coefficient 95 aux nœuds face à PM95.f32 ; profil.
    pm, bm95 = ev[1]["h"].max(0), ev[1]["h"].min(0)
    pm95 = mce.evaluation.surface("PM95", xn, yn)
    zh = mce.evaluation.surface("ZH", xn, yn)
    ecart = pm - pm95
    ok(np.abs(ecart[1:]).max() < 0.35, f"PM du coefficient 95 aux nœuds face à maree/PM95.f32 : {ecart[1:].min():+.2f} à "
                                       f"{ecart[1:].max():+.2f} m (médiane {np.median(ecart[1:]):+.2f}) ; premier nœud, "
                                       f"en mer : {ecart[0]:+.2f} m")
    fig, ax = plt.subplots(figsize=(14, 6))
    ax.plot(r["s_noeuds"] / 1000, pm, "r-", label="PM, coefficient 95 (nœuds)")
    ax.plot(r["s_noeuds"] / 1000, pm95, "r--", label="maree/PM95.f32")
    ax.plot(r["s_noeuds"] / 1000, bm95, "b-", label="BM, coefficient 95 (nœuds)")
    ax.plot(r["s_noeuds"] / 1000, ev[0]["h"].max(0), "m-", lw=0.8, label="PM, coefficient 45")
    ax.plot(r["s_noeuds"] / 1000, ev[0]["h"].min(0), "c-", lw=0.8, label="BM, coefficient 45")
    ax.plot(r["s_noeuds"] / 1000, zh, "k--", label="maree/ZH.f32")
    ax.axhline(BM_PORT_JEROME, color="gray", lw=0.5)
    for nom, s in r["s_stations"].items():
        if s <= r["s_noeuds"][-1]:
            ax.axvline(s / 1000, color="k", lw=0.4)
            ax.text(s / 1000, 0.3, nom, rotation=90, fontsize=7, va="bottom")
    ax.set_xlabel("abscisse sur l'axe depuis le premier nœud (km)")
    ax.set_ylabel("m NM")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)
    ax.set_title("Seine : pleines et basses mers des nœuds (moteur) ; PM95 et ZH des surfaces du monde")
    fig.tight_layout()
    fig.savefig(mce.CAPTURES / "03_profil_pm_bm.png", dpi=90)
    plt.close(fig)

    # 6. Plans d'eau et masques, par le moteur.
    doc = json.loads((mce.DOSSIER / "plans_eau.json").read_text(encoding="utf-8"))
    # Biefs : mouillage du monde sous le niveau tenu (fonds_25 des tuiles de 9 dans le plan) face au mouillage de la
    # fiche ; et, si la fiche le porte, le zéro des sondes (zero_ign69) : fond = niveau_ign69 − mouillage, en IGN69.
    xf, yf, zf = mce.fonds_25()
    vus = set()
    for nom in mce.bases():
        for cle, b in mce.fiche(nom).get("eau", {}).get("biefs", {}).items():
            if cle in vus or "plan" in b:   # bief tenu par le plan d'un maître : pas de plan bief-… (maree_cours_eau)
                continue
            vus.add(cle)
            plan = next(p for p in doc["plans"] if p["id"] == f"bief-{cle.replace('/', '-')}")
            dans = shapely.contains_xy(shapely.Polygon(plan["contour"]), xf, yf)
            mouillage = plan["niveau_m"] - zf[dans]
            # Le fond du monde est niveau_ign69 − NM du lieu − mouillage (base_fonds) ; le NM en IGN69 varie le long du
            # canal (0,647 à 0,720 m de Caen à Ouistreham, 21/11/2026), le niveau tenu est un seul nombre en m NM.
            ok(dans.any() and np.abs(mouillage - b["mouillage"]).max() < PENTE_NM,
               f"{plan['id']} ({nom}) : mouillage du monde sous le niveau tenu {mouillage.min():.3f} à "
               f"{mouillage.max():.3f} m sur {dans.sum()} mailles de 25 m, fiche {b['mouillage']} m (écart : le NM varie "
               "le long du canal, le niveau tenu est pris au centre)")
            if "zero_ign69" in b:
                print(f"  {plan['id']} : sonde au zéro du port {b['niveau_ign69'] - b['mouillage'] - b['zero_ign69']:+.2f} m "
                      f"(zero_ign69 {b['zero_ign69']} m)")
    points, quoi = [], []
    for p in doc["plans"]:
        c = shapely.point_on_surface(shapely.Polygon(p["contour"]))
        points.append((c.x, c.y))
        quoi.append(p)
    for mq in doc["masques"]:
        coeur = shapely.buffer(shapely.Polygon(mq["contour"]), -mq["bordure_m"])
        if coeur.is_empty:
            print(f"  {mq['id']} : plus étroit que deux bordures, pas de cœur à contrôler")
            continue
        c = shapely.point_on_surface(coeur)
        points.append((c.x, c.y))
        quoi.append(mq)
    pts_p = np.array(points)
    res = moteur(pts_p[:, 0], pts_p[:, 1], tau[::5], (20.0, 45.0, 95.0, 120.0))
    for k, p in enumerate(quoi):
        h = np.concatenate([d["h"][:, k] for d in res])
        c = np.concatenate([np.hypot(d["e"][:, k], d["n"][:, k]) for d in res])
        if "regime" in p and p["regime"] == "niveau_fixe":
            ok(np.ptp(h) == 0 and abs(h[0] - p["niveau_m"]) < 1e-9 and c.max() == 0,
               f"{p['id']} : niveau tenu à {h[0]:+.3f} m NM, courant nul, aux coefficients 20 à 120 sur tout le cycle")
        elif "regime" in p and p["regime"] == "ecluse":
            ok(c.max() == 0 and h.min() > -1.0,
               f"{p['id']} (écluse) : courant nul ; niveau de {h.min():+.2f} à {h.max():+.2f} m NM (au plus bas PM − 0,50 m)")
        elif "facteur" in p:
            ok(c.max() < 1e-9, f"{p['id']} : courant éteint au cœur du masque ({shapely.Polygon(p['contour']).area / 1e4:.0f} ha)")
    fig, axs = plt.subplots(1, 2, figsize=(18, 8))
    for ax, ((x0, x1), (y0, y1)) in zip(axs, (((602000, 609500), (464000, 473500)), ((575000, 660000), (440000, 480000)))):
        for p in doc["masques"]:
            ax.fill(*np.array(p["contour"]).T, color="red", alpha=0.4, lw=0)
        for p in doc["plans"]:
            ax.fill(*np.array(p["contour"]).T, color="green", alpha=0.6, lw=0)
            if "porte" in p:
                ax.plot(*p["porte"], "k*", ms=12)
        for k in range(len(xn) - 1):
            seg = shapely.buffer(shapely.LineString(r["xy"][k:k + 2]), float(max(r["demi_largeur"][k:k + 2])),
                                 cap_style="flat")
            ax.fill(*seg.exterior.xy, color="tab:blue", alpha=0.15, lw=0)
        ax.plot(xn, yn, "b.-", ms=3)
        ax.set_xlim(x0, x1)
        ax.set_ylim(y0, y1)
        ax.set_aspect("equal")
        ax.grid(alpha=0.3)
    axs[0].set_title("Le Havre et Port 2000 : plan d'eau à écluse (vert, porte : étoile), masques (rouge), couloir de la Seine")
    axs[1].set_title("De l'embouchure à la limite simulée ; canal de Caen à la mer (vert, au sud-ouest)")
    fig.tight_layout()
    fig.savefig(mce.CAPTURES / "04_plans_eau_masques.png", dpi=90)
    plt.close(fig)
    print("Contrôles passés ; images dans", mce.CAPTURES)
