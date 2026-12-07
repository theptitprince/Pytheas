# ETDEL © 2026 — étude des fonds de la base : variantes des grilles, recalculées en mémoire, et leur coût au réalisme
import json as _json

from commun import *
from outils.monde_s57 import derives as DV

jeux = [preparer_jeu(jeu_derives()), preparer_jeu(jeu_cellule())]
borne = plancher(jeux[0]["carte"])   # plancher de la carte de la base (dérivés = cellule pour DEPARE)
t("carte gravée")

# --- base au plus proche aux niveaux 15 et 13 (maille de 25 m qui contient le centre), au lieu du bilinéaire
_base_orig = grilles._base


def _base_proche(Sv, pas, i, j):
    if pas > 10 or not Sv.get("proche"):
        return _base_orig(Sv, pas, i, j)
    x, y = (i + 0.5) * pas, (j + 0.5) * pas
    sortie = np.full(i.shape, np.nan, np.float32)
    dedans = (x >= bx0) & (x <= bx1) & (y >= by0) & (y <= by1)
    l, c = indices(x[dedans], y[dedans])
    sortie[dedans] = zb[l, c]
    return sortie


grilles._base = _base_proche

# --- F5 des seuls contours (R1 : le MNT d'un maître ne sert plus hors de son contour)
X0, Y0 = S["boite"]
f5_contours = np.full(S["f5"].shape, np.nan, np.float32)
for m in S["maitres"]:
    z, (x0, y0, _, _) = S["mnt"][m]
    l, c = round((y0 - Y0) / 5), round((x0 - X0) / 5)
    fen = f5_contours[l:l + z.shape[0], c:c + z.shape[1]]
    libre = np.isnan(fen) & shapely.contains_xy(S["contour"][m], *np.meshgrid(x0 + 2.5 + 5 * np.arange(z.shape[1]),
                                                                                y0 + 2.5 + 5 * np.arange(z.shape[0])))
    fen[libre] = z[libre]


def base25():
    """Niveau « 25 » (E) : le MNT de la base à son pas, nœuds aux centres de ses mailles, sur l'emprise du monde
    d'aujourd'hui seulement (là où un niveau répond à la maille) : E n'agrandit pas le monde."""
    a = zb.astype(np.float32).copy()
    a[np.isnan(lire_maille(mosaiques_livrees(), X, Y)[0])] = np.nan
    return (round(bx0 / 25), round(by0 / 25), a, 25)


def construire(nom):
    regle = {"B": "B", "C": "C"}.get(nom.split("+")[0], "A")
    Sv = variante_regle(regle, f5_contours if "R1" in nom else None)
    Sv["proche"] = "N" in nom.split("+")
    mos = assembler(Sv)
    parts = nom.split("+")
    if "F" in parts or "Fb" in parts:
        mos = borner(mos, borne, (11, 9), bilineaire="Fb" in parts)
    if "R2" in parts:
        mos = borner(mos, borne, (15, 13), bilineaire=False, hors_autres=True)
    if "E" in parts:
        mos = dict(mos)
        mos[25] = base25()
    return mos


if __name__ == "__main__":
    VARIANTES = ["A", "B", "C", "E", "F", "Fb", "A+N", "A+R1", "A+N+R1", "A+N+R2", "E+N+R1", "E+N+R2", "Fb+N+R1",
                 "Fb+N+R2", "C+N+R1"]
    resultats = {}
    for nom in VARIANTES:
        mos = construire(nom)
        r = {}
        for lecture in ("maille", "moteur"):
            alt, niv = lire(mos, lecture)
            for j in jeux:
                c = controle(j, alt, niv)
                c.pop("faux")
                r[f"{lecture}/{j['nom']}"] = c
            if lecture == "maille":
                r["realisme"] = realisme(alt)
                r["realisme_niveaux"] = {}
                for z in (11, 9):   # chaque niveau seul, sur toute sa couverture : le terrain.glb de ce niveau
                    a1, _ = lire_maille({z: mos[z]}, X, Y)
                    eau_b, eau_m = ALTB <= PM, a1 <= PM
                    D = DANS_BASE & ~EXCLUS & np.isfinite(a1)
                    r["realisme_niveaux"][z] = {
                        "terre_eau_ha": round((D & ~eau_b & eau_m).sum() * HA),
                        "eau_terre_ha": round((D & eau_b & ~eau_m).sum() * HA),
                        "terre_eau_m": round(float(distance_a_la_cote(D & ~eau_b & eau_m, None).max(initial=0)))}
        resultats[nom] = r
        m, mo = r["maille/dérivés"], r["moteur/dérivés"]
        print(f"{nom:9s} maille {m['mailles']} {m['par_niveau']} iso {m['iso']}/{r['maille/cellule']['iso']} | moteur "
              f"{mo['mailles']} {mo['par_niveau']} iso {mo['iso']}/{r['moteur/cellule']['iso']} | {r['realisme']} | "
              f"{r['realisme_niveaux']}", flush=True)

    # --- D : la carte suit la grille. Fond de la carte tiré du fond du monde lu par le moteur aux centres des mailles de
    # 25 m, par les fonctions de derives (fond_carte : le moins profond des neuf voisins ; lisser : une passe), sans les
    # terres ni les ouvrages du maître ; DRVAL1 = isobathe sous ce fond (estran : ZH − PM95 du lieu).
    livre = mosaiques_livrees()
    alt_m, niv_m = lire(livre, "moteur")
    prof = ZH - alt_m
    eau = np.isfinite(jeux[0]["carte"])
    en_mer = np.where(np.isfinite(prof), prof, np.inf)
    fond = DV.lisser(DV.fond_carte(en_mer))[1:-1, 1:-1]
    iso = np.array(DV.ISOBATHES)
    drval_d = np.where(fond < 0, ZH - PM, iso[np.clip(np.searchsorted(iso, fond, side="right") - 1, 0, None)])
    drval_d = np.where(eau & np.isfinite(fond), drval_d, np.nan)
    jd = dict(jeux[0], carte=drval_d, iso=np.empty((0, 3)), sondes=np.empty((0, 3)))
    rd = {}
    for lecture in ("maille", "moteur"):
        alt, niv = lire(livre, lecture)
        c = controle(jd, alt, niv)
        c.pop("faux")
        rd[lecture] = c
    avant = jeux[0]["carte"]
    ok = eau & np.isfinite(drval_d)
    plus_prof = ok & (drval_d > avant + PREC)
    moins_prof = ok & (drval_d < avant - PREC)
    estran_perdu = ok & (avant < 0) & (drval_d >= 0)
    estran_cree = ok & (avant >= 0) & (drval_d < 0)
    rd["carte"] = {"plus_profonde_ha": round(plus_prof.sum() * HA), "taches_plus_profondes": composantes(plus_prof),
                   "moins_profonde_ha": round(moins_prof.sum() * HA), "estran_perdu_ha": round(estran_perdu.sum() * HA),
                   "estran_cree_ha": round(estran_cree.sum() * HA), "eau_carte_sur_terre_monde": int((ok & (alt_m > PM)).sum())}
    resultats["D"] = rd
    print("D", rd)

    # --- E : poids d'une grille de la base à 25 m là où ni le 15 ni le 13 ne répond
    _, niv_l = lire(livre, "maille")
    n11_9 = int(np.isin(niv_l, (11, 9)).sum())
    resultats["E_poids"] = {"mailles_11_9": n11_9, "Mo_11_9": round(n11_9 * 4 / 1e6, 1),
                            "Mo_rectangle_base": round(zb.size * 4 / 1e6, 1),
                            "Mo_11_9_aujourdhui": round(sum(np.isfinite(livre[z][2]).sum() for z in (11, 9)) * 4 / 1e6, 1)}
    print("E poids", resultats["E_poids"])
    _json.dump(resultats, open(ICI / "etude.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1,
               default=lambda o: {str(k): v for k, v in o.items()} if isinstance(o, dict) else str(o))
    t("fin")
