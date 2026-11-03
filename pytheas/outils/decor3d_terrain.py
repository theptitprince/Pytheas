# ETDEL © 2026 — décor 3D (J11c) : terrain d'une tuile (MNT au ZH, masque des terres, maillage coupé au bord de l'eau)
"""Terrain d'une tuile du décor 3D.

1. **Grilles fines** (`SolTuile`) : hauteur au-dessus du ZH et masque des terres échantillonnés au pas `pas_mnt` (2 m)
   sur toute la tuile, dans le plan de calcul : MNT de l'IGN (RGE ALTI, IGN69) ou DTM de l'Environment Agency (ODN) ;
   eau = case sans donnée du MNT (mer), surface hydrographique de marée de la BD TOPO (bassins, darses, fleuve) ou
   jetée pleine de la zone (gardée par le décor simple) ; terre de la zone (carte) sans donnée du MNT : altitude de
   cette terre (terre-plein récent).
2. **Maillage** (`mailler`) au pas du niveau : grille régulière sur les terres ; les mailles à cheval sur le bord de
   l'eau sont découpées par la méthode des carrés marchants (Lorensen et Cline 1987, version 2D), le point de passage
   sur chaque arête étant cherché sur la grille fine (précision 2 m) ; un mur vertical descend du bord jusqu'au
   `fond` (m sous le ZH) : quais et pieds de falaise nets, jamais de surface d'eau ; jupes de `jupe` m sous les bords de
   la tuile (raccord entre niveaux voisins). Normales lissées sur le terrain, plates sur les murs. Coordonnées de
   texture : position de chaque sommet dans l'image de l'orthophoto (latitude, longitude).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from pytheas.outils.decor3d_raster import GrilleGeo, remplir


@dataclass
class SolTuile:
    """Grilles fines d'une tuile : point (r, c) en n = n1 − r·pas, e = e0 + c·pas, r et c de 0 à N."""
    n_c: float
    e_c: float
    taille: float
    pas: float
    hauteur: np.ndarray            # (N+1, N+1) m au-dessus du ZH, NaN sur l'eau
    terre: np.ndarray              # (N+1, N+1) bool
    lat: np.ndarray                # (N+1, N+1) pour les textures
    lon: np.ndarray
    remarques: list[str] = field(default_factory=list)
    brut: np.ndarray | None = None  # hauteur avant la découpe de l'eau (pied des bâtiments sur l'eau, pylônes)

    def hauteur_en(self, x: np.ndarray, z: np.ndarray, brute: bool = False) -> np.ndarray:
        """Hauteur au point (X, Z) de la tuile (bilinéaire), NaN sur l'eau (ou hors données si `brute`)."""
        from pytheas.outils.decor3d_raster import bilineaire
        demi = 0.5 * self.taille
        grille = self.brut if (brute and self.brut is not None) else self.hauteur
        return bilineaire(grille, (demi + np.asarray(z)) / self.pas, (np.asarray(x) + demi) / self.pas)

    @property
    def n1(self) -> float:
        return self.n_c + 0.5 * self.taille

    @property
    def e0(self) -> float:
        return self.e_c - 0.5 * self.taille

    @property
    def cote(self) -> int:
        return self.hauteur.shape[0] - 1


def grille_latlon(plan, n1: float, e0: float, pas: float, cote: int, grossier: int = 25) -> tuple[np.ndarray, np.ndarray]:
    """Latitude et longitude des points (r, c) de la grille fine, calculées tous les `grossier` points par le plan de
    calcul et interpolées linéairement entre eux (écart sub-millimétrique sur 50 m)."""
    k = np.arange(0, cote + grossier, grossier)
    k[-1] = min(k[-1], cote) if k[-1] >= cote else k[-1]
    k = np.unique(np.minimum(k, cote))
    rr, cc = np.meshgrid(k, k, indexing="ij")
    lat_g, lon_g = plan.vers_wgs84((n1 - rr * pas).ravel(), (e0 + cc * pas).ravel())
    lat_g = lat_g.reshape(rr.shape)
    lon_g = lon_g.reshape(rr.shape)
    tout = np.arange(cote + 1)
    def interp2(v):
        lignes = np.array([np.interp(tout, k, v[i]) for i in range(len(k))])
        return np.array([np.interp(tout, k, lignes[:, j]) for j in range(cote + 1)]).T
    return interp2(lat_g), interp2(lon_g)


def construire_sol(plan, n_c: float, e_c: float, taille: float, pas: float, p: dict, *, mnt_ign: GrilleGeo | None = None,
                   dtm_ea: GrilleGeo | None = None, eaux: list[list[np.ndarray]] = (),
                   terres_zone: list[tuple[list[np.ndarray], float]] = (),
                   jetees: list[list[np.ndarray]] = ()) -> SolTuile:
    """Grilles fines d'une tuile. `mnt_ign` en (lon, lat) et altitudes IGN69 ; `dtm_ea` en (est, nord) OSGB et altitudes
    ODN ; `eaux`, `jetees` : anneaux (k, 2) en (e, n) ; `terres_zone` : (anneaux (e, n), altitude au-dessus du ZH)."""
    cote = int(round(taille / pas))
    n1 = n_c + 0.5 * taille
    e0 = e_c - 0.5 * taille
    lat, lon = grille_latlon(plan, n1, e0, pas, cote)
    h = np.full(lat.shape, np.nan)
    if mnt_ign is not None:
        h = mnt_ign.echantillonner(lon, lat) - p["zh_ign69"]
    if dtm_ea is not None:
        from pytheas.outils.decor3d_zone import osgb_depuis_wgs84
        est, nord = osgb_depuis_wgs84(lat.ravel(), lon.ravel())
        h_ea = (dtm_ea.echantillonner(est, nord) + p["ecart_odn_ign69"] - p["zh_ign69"]).reshape(lat.shape)
        h = np.where(np.isfinite(h), h, h_ea)
    terre = np.isfinite(h)

    def masque(anneaux_en):
        px = [np.column_stack([(a[:, 0] - e0) / pas + 0.5, (n1 - a[:, 1]) / pas + 0.5]) for a in anneaux_en]
        return remplir(px, cote + 1, cote + 1)

    def recoupe(anneaux_en) -> bool:
        a = anneaux_en[0]
        return not (a[:, 0].max() < e0 or a[:, 0].min() > e0 + taille or a[:, 1].max() < n1 - taille
                    or a[:, 1].min() > n1)

    dans_la_zone = np.zeros_like(terre)
    for anneaux, altitude in terres_zone:
        if recoupe(anneaux):
            m = masque(anneaux)
            dans_la_zone |= m
            dedans = m & ~terre
            if dedans.any():
                h[dedans] = altitude
                terre |= dedans
    if terres_zone:
        # Hors des terres de la carte, seules les hauteurs au-dessus de seuil_estran restent à terre (le DTM de l'EA
        # interpole la surface de l'eau des ports et de l'estran : ~ +0,5 m au ZH à Douvres).
        terre &= dans_la_zone | (np.nan_to_num(h, nan=-1e9) > float(p.get("seuil_estran", 1.0)))
    retire = np.zeros_like(terre)
    for poly in list(eaux) + list(jetees):
        if recoupe(poly):
            retire |= masque(poly)
    terre &= ~retire
    brut = h.copy()
    h = np.where(terre, h, np.nan)
    return SolTuile(n_c, e_c, taille, pas, h, terre, lat, lon, brut=brut)


@dataclass
class Maillage:
    positions: np.ndarray          # (k, 3) X, Y, Z de la tuile
    normales: np.ndarray
    uv: np.ndarray | None
    indices: np.ndarray            # (m, 3)
    latlon: np.ndarray | None = None   # (k, 2) des sommets (couleurs du lointain)
    sommets_dessus: int = -1           # lointain : nombre de sommets du dessus (avant les murs)


def _normales_lissees(pos: np.ndarray, tri: np.ndarray) -> np.ndarray:
    a, b, c = pos[tri[:, 0]], pos[tri[:, 1]], pos[tri[:, 2]]
    f = np.cross(b - a, c - a)
    n = np.zeros_like(pos)
    for k in range(3):
        np.add.at(n, tri[:, k], f)
    longueur = np.linalg.norm(n, axis=1, keepdims=True)
    n = np.where(longueur > 1e-12, n / np.maximum(longueur, 1e-12), np.array([0.0, 1.0, 0.0]))
    return n


def mailler(sol: SolTuile, pas_maillage: float, fond: float, jupe: float) -> tuple[Maillage | None, Maillage | None]:
    """Maillage du terrain (dessus) et des murs du bord de l'eau et des jupes d'une tuile au pas voulu (multiple du pas
    fin). Coordonnées : X = e − e_c, Y = hauteur, Z = −(n − n_c)."""
    k = int(round(pas_maillage / sol.pas))
    N = sol.cote // k                                      # mailles par côté
    H = sol.hauteur
    T = sol.terre
    rr = np.arange(N + 1) * k                              # indices fins des sommets
    terre_s = T[np.ix_(rr, rr)]
    h_s = H[np.ix_(rr, rr)]
    # Sommets de la grille : numéro (R, C) → R·(N+1) + C ; position en (e, n).
    demi = 0.5 * sol.taille
    sommets_x: list[float] = []
    sommets_z: list[float] = []
    sommets_y: list[float] = []
    sommets_rc: list[tuple[float, float]] = []             # position fine continue (r, c) pour lat/lon
    numero = -np.ones((N + 1, N + 1), dtype=np.int64)
    R, C = np.nonzero(terre_s)
    numero[R, C] = np.arange(len(R))
    gx = (C * k * sol.pas - demi)
    gz = -(demi - R * k * sol.pas)                          # n − n_c = demi − r·pas ; Z = −(n − n_c)
    gy = h_s[R, C]
    sommets_x = list(gx)
    sommets_z = list(gz)
    sommets_y = list(gy)
    sommets_rc = list(zip((R * k).astype(float), (C * k).astype(float)))
    triangles: list[tuple[int, int, int]] = []
    murs: list[tuple[np.ndarray, np.ndarray]] = []          # (haut1, haut2) points (x, y, z) du bord, terre à gauche
    croisements: dict[tuple, int] = {}

    def croisement(ra: int, ca: int, rb: int, cb: int) -> int:
        """Sommet du passage terre → eau sur l'arête de (ra, ca) (terre) vers (rb, cb) (eau), indices de maille."""
        cle = (ra, ca, rb, cb)
        if cle in croisements:
            return croisements[cle]
        fa = (ra * k, ca * k)
        fb = (rb * k, cb * k)
        dernier = fa
        for s in range(1, k + 1):
            r = fa[0] + (fb[0] - fa[0]) * s // k
            c = fa[1] + (fb[1] - fa[1]) * s // k
            if not T[r, c]:
                break
            dernier = (r, c)
        else:
            dernier = (fb[0] - (fb[0] - fa[0]) // k, fb[1] - (fb[1] - fa[1]) // k)
        # Point du bord : milieu entre la dernière case de terre et la suivante.
        pr = dernier[0] + 0.5 * (fb[0] - fa[0]) / k
        pc = dernier[1] + 0.5 * (fb[1] - fa[1]) / k
        hauteur = H[dernier]
        if not np.isfinite(hauteur):
            hauteur = h_s[ra, ca]
        sommets_x.append(pc * sol.pas - demi)
        sommets_z.append(-(demi - pr * sol.pas))
        sommets_y.append(float(hauteur))
        sommets_rc.append((pr, pc))
        croisements[cle] = len(sommets_x) - 1
        return croisements[cle]

    # Mailles : coins dans l'ordre trigonométrique du plan (e, n) : SO, SE, NE, NO.
    pleines = terre_s[1:, :-1] & terre_s[1:, 1:] & terre_s[:-1, 1:] & terre_s[:-1, :-1]
    Rp, Cp = np.nonzero(pleines)
    so = numero[Rp + 1, Cp]
    se = numero[Rp + 1, Cp + 1]
    ne = numero[Rp, Cp + 1]
    no = numero[Rp, Cp]
    tri_pleins = np.concatenate([np.column_stack([so, se, ne]), np.column_stack([so, ne, no])])
    mixtes = (terre_s[1:, :-1] | terre_s[1:, 1:] | terre_s[:-1, 1:] | terre_s[:-1, :-1]) & ~pleines
    for r, c in zip(*np.nonzero(mixtes)):
        coins = [(r + 1, c), (r + 1, c + 1), (r, c + 1), (r, c)]
        etats = [bool(terre_s[a, b]) for a, b in coins]
        poly: list[int] = []
        bords: list[int] = []                    # positions dans poly des points de passage
        for m in range(4):
            a = coins[m]
            b = coins[(m + 1) % 4]
            if etats[m]:
                poly.append(int(numero[a]))
                if not etats[(m + 1) % 4]:
                    poly.append(croisement(a[0], a[1], b[0], b[1]))
                    bords.append(len(poly) - 1)
            elif etats[(m + 1) % 4]:
                poly.append(croisement(b[0], b[1], a[0], a[1]))
                bords.append(len(poly) - 1)
        if len(poly) >= 3:
            for t in range(1, len(poly) - 1):
                triangles.append((poly[0], poly[t], poly[t + 1]))
        # Murs : du point de sortie (terre → eau) au point d'entrée suivant (eau → terre), terre à gauche.
        for m in range(len(poly)):
            a, b = poly[m], poly[(m + 1) % len(poly)]
            if m in bords and ((m + 1) % len(poly)) in bords:
                murs.append((a, b))
    P = np.column_stack([sommets_x, sommets_y, sommets_z]).astype(np.float64)
    if len(tri_pleins) or triangles:
        tri = np.concatenate([tri_pleins.reshape(-1, 3), np.array(triangles, dtype=np.int64).reshape(-1, 3)])
    else:
        tri = np.zeros((0, 3), dtype=np.int64)
    if len(tri) == 0:
        return None, None
    utilises = np.unique(tri)
    renum = -np.ones(len(P), dtype=np.int64)
    renum[utilises] = np.arange(len(utilises))
    rc = np.array(sommets_rc, dtype=np.float64)[utilises]
    dessus = Maillage(P[utilises], np.zeros((len(utilises), 3)), None, renum[tri])
    dessus.normales = _normales_lissees(dessus.positions, dessus.indices)
    dessus.latlon = _latlon_rc(sol, rc)
    # Murs du bord de l'eau et jupes des bords de la tuile.
    quads: list[tuple[np.ndarray, np.ndarray, float]] = []   # (haut1, haut2, bas)
    for a, b in murs:
        quads.append((P[a], P[b], fond))
    for (ra, ca), (rb, cb) in (_aretes_bord(N) if jupe > 0.0 else ()):
        if terre_s[ra, ca] and terre_s[rb, cb]:
            pa, pb = P[numero[ra, ca]], P[numero[rb, cb]]
            quads.append((pa, pb, min(pa[1], pb[1]) - jupe))
    murs_m = _murs(quads, sol) if quads else None
    return dessus, murs_m


def _aretes_bord(N: int):
    """Arêtes du bord de la tuile, parcourues terre à gauche (sens trigonométrique du plan (e, n))."""
    for c in range(N):                      # bord sud (r = N), vers l'est
        yield (N, c), (N, c + 1)
    for r in range(N, 0, -1):               # bord est (c = N), vers le nord
        yield (r, N), (r - 1, N)
    for c in range(N, 0, -1):               # bord nord (r = 0), vers l'ouest
        yield (0, c), (0, c - 1)
    for r in range(N):                      # bord ouest (c = 0), vers le sud
        yield (r, 0), (r + 1, 0)


def _latlon_rc(sol: SolTuile, rc: np.ndarray) -> np.ndarray:
    from pytheas.outils.decor3d_raster import bilineaire
    lat = bilineaire(sol.lat, rc[:, 0], rc[:, 1])
    lon = bilineaire(sol.lon, rc[:, 0], rc[:, 1])
    return np.column_stack([lat, lon])


def _murs(quads, sol: SolTuile) -> Maillage:
    """Quadrilatères verticaux (haut1, haut2, bas) : la terre est à gauche du segment haut1 → haut2 vu de dessus (plan
    (e, n)) ; la face regarde l'eau (à droite)."""
    pos = []
    nor = []
    ll = []
    for h1, h2, bas in quads:
        if max(h1[1], h2[1]) <= bas:
            continue
        b1 = np.array([h1[0], min(bas, h1[1]), h1[2]])
        b2 = np.array([h2[0], min(bas, h2[1]), h2[2]])
        d = h2 - h1
        # Direction (e, n) = (dX, −dZ) ; droite = (dn, −de) → en X, Z : (−dZ… ) calculée directement :
        droite = np.array([-d[2], 0.0, d[0]])                     # (e, n) → droite = (d_n, −d_e) ; X = e, Z = −n
        longueur = np.linalg.norm(droite)
        if longueur < 1e-6:
            continue
        droite /= longueur
        pos += [h1, b1, b2, h2]
        nor += [droite] * 4
    if not pos:
        return None
    P = np.array(pos)
    Nn = np.array(nor)
    q = np.arange(len(P) // 4) * 4
    tri = np.concatenate([np.column_stack([q, q + 1, q + 2]), np.column_stack([q, q + 2, q + 3])])
    # Sens : la normale géométrique doit suivre la normale voulue (faces avant tournées vers l'eau).
    a, b, c = P[tri[:, 0]], P[tri[:, 1]], P[tri[:, 2]]
    geo = np.cross(b - a, c - a)
    inverser = np.einsum("ij,ij->i", geo, Nn[tri[:, 0]]) < 0
    tri[inverser] = tri[inverser][:, [0, 2, 1]]
    # Coordonnées de texture : celles du haut du mur (pied et sommet au même point de l'image).
    demi = 0.5 * sol.taille
    rc = np.column_stack([(demi + P[:, 2]) / sol.pas, (P[:, 0] + demi) / sol.pas])
    m = Maillage(P, Nn, None, tri)
    m.latlon = _latlon_rc(sol, rc)
    return m


def uv_image(latlon: np.ndarray, boite: tuple[float, float, float, float]) -> np.ndarray:
    """Coordonnées de texture (u, v) d'une image couvrant la boîte (lat_min, lon_min, lat_max, lon_max), v vers le bas."""
    lat0, lon0, lat1, lon1 = boite
    return np.column_stack([(latlon[:, 1] - lon0) / (lon1 - lon0), (lat1 - latlon[:, 0]) / (lat1 - lat0)])


def couleur_falaise_pente(normales: np.ndarray) -> np.ndarray:
    """Part de « falaise » (0 à 1) selon la pente, pour les couleurs par sommet du lointain (pente > 50° : falaise)."""
    pente = np.degrees(np.arccos(np.clip(normales[:, 1], -1.0, 1.0)))
    return np.clip((pente - 35.0) / 20.0, 0.0, 1.0)


def mailler_lointain(plan, brut: dict, p: dict, hauteur_de, couleurs: GrilleGeo | None) -> Maillage | None:
    """Silhouette de toute l'emprise au pas `pas_lointain` : grille sur les terres (hauteur au-dessus du ZH connue),
    mailles à cheval découpées comme les tuiles (sans recherche fine : bord au milieu de l'arête), murs jusqu'au fond ;
    couleurs par sommet (Sentinel-2 cloudless, falaises à la couleur de la craie). Coordonnées : X = e, Z = −n (repère
    de la zone, origine du plan de calcul)."""
    emprise = brut["emprise"]
    pas = float(p["pas_lointain"])
    n = np.arange(emprise["n_max"], emprise["n_min"] - pas, -pas)
    e = np.arange(emprise["e_min"], emprise["e_max"] + pas, pas)
    ee, nn = np.meshgrid(e, n)
    lat, lon = plan.vers_wgs84(nn.ravel(), ee.ravel())
    h = hauteur_de(lat, lon).reshape(nn.shape)
    terre = np.isfinite(h)
    if not terre.any():
        return None
    # Une SolTuile « rectangulaire » : réutilise le maillage par carrés marchants au pas de la grille.
    taille = max(len(n), len(e)) - 1
    H = np.full((taille + 1, taille + 1), np.nan)
    T = np.zeros((taille + 1, taille + 1), dtype=bool)
    LA = np.zeros((taille + 1, taille + 1))
    LO = np.zeros((taille + 1, taille + 1))
    H[:len(n), :len(e)] = h
    T[:len(n), :len(e)] = terre
    LA[:len(n), :len(e)] = lat.reshape(nn.shape)
    LO[:len(n), :len(e)] = lon.reshape(nn.shape)
    demi = 0.5 * taille * pas
    sol = SolTuile(n[0] - demi, e[0] + demi, taille * pas, pas, H, T, LA, LO)
    dessus, murs = mailler(sol, pas, p["fond"], 0.0)
    if dessus is None:
        return None
    # Repère de la zone : X = e, Z = −n.
    decal = np.array([sol.e_c, 0.0, -sol.n_c])
    morceaux = [dessus] + ([murs] if murs is not None else [])
    pos, nor, ind, ll = [], [], [], []
    base = 0
    for m in morceaux:
        pos.append(m.positions + decal)
        nor.append(m.normales)
        ind.append(m.indices + base)
        ll.append(m.latlon)
        base += len(m.positions)
    resultat = Maillage(np.concatenate(pos), np.concatenate(nor), None, np.concatenate(ind))
    resultat.latlon = np.concatenate(ll)
    resultat.sommets_dessus = len(dessus.positions)          # les suivants : murs du bord de l'eau
    return resultat


def sol_batiments_mns(sol: SolTuile, surface: SolTuile, seuil: float = 2.5, rugosite_max: float = 0.6,
                      aire_min_cases: int = 8, sol_min: float = -1e9) -> SolTuile | None:
    """Bâtiments tirés du modèle numérique de surface (repli sans emprises publiées, côté anglais) : cases de la grille
    fine où la surface (premier retour LiDAR) dépasse le terrain de plus de `seuil` m et dont la surface est lisse
    (|laplacien| moyen sur 3 × 3 cases < `rugosite_max` m : toits plans, pas d'arbres), nettoyées par une ouverture
    morphologique ; terrain au-dessus de `sol_min` (m au ZH) seulement : ni jetées ni navires sur l'eau (le DTM y
    interpole la surface de l'eau) ; rend une SolTuile « bâtie » (hauteur = surface) à mailler comme un terrain.
    Seuils ESTIME (ordre de grandeur des méthodes de segmentation de MNS normalisés)."""
    from pytheas.outils.decor3d_raster import dilater
    d = surface.hauteur
    h = sol.brut if sol.brut is not None else sol.hauteur
    ndsm = d - h
    lap = np.zeros_like(d)
    lap[1:-1, 1:-1] = np.abs(4 * d[1:-1, 1:-1] - d[:-2, 1:-1] - d[2:, 1:-1] - d[1:-1, :-2] - d[1:-1, 2:])
    lisse = np.zeros_like(d)
    lisse[1:-1, 1:-1] = sum(lap[1 + a:lap.shape[0] - 1 + a, 1 + b:lap.shape[1] - 1 + b]
                            for a in (-1, 0, 1) for b in (-1, 0, 1)) / 9.0
    bati = np.isfinite(ndsm) & (ndsm > seuil) & (lisse < rugosite_max) & sol.terre & (np.nan_to_num(h, nan=-1e9) > sol_min)
    bati = ~dilater(~bati, 1)            # érosion
    bati = dilater(bati, 1) & sol.terre  # dilatation
    if bati.sum() < aire_min_cases:
        return None
    return SolTuile(sol.n_c, sol.e_c, sol.taille, sol.pas, np.where(bati, d, np.nan), bati, sol.lat, sol.lon)
